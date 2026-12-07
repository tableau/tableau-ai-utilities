#!/usr/bin/env python3
"""Build/check the conservative text-only .tskill release profile; never install."""
from __future__ import annotations
import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile
import zlib

MAX_FILES = 500
MAX_MEMBER = 10 * 1024 * 1024
MAX_TOTAL = 50 * 1024 * 1024
EXTENSIONS = {".md", ".py", ".txt"}
ROOT_FILES = {"SKILL.md", "README.md"}
RESERVED = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)", re.I)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def portable_name(name):
    require(isinstance(name, str) and name, "member name is empty")
    require(not any(c in name for c in "\\:\x00"), f"unsafe member path: {name!r}")
    parts = name.split("/")
    require(all(part not in {"", ".", ".."} for part in parts), f"unsafe member path: {name!r}")
    for part in parts:
        require(not any(unicodedata.category(c) == "Cc" or c in '<>\"|?*' for c in part), "nonportable filename")
        require(not part.endswith((".", " ")) and not RESERVED.match(part), "nonportable filename")
    allowed = name in ROOT_FILES or (len(parts) == 2 and parts[0] == "skill-expertise"
                                    and Path(parts[1]).suffix in EXTENSIONS)
    require(allowed, f"unsupported release member: {name}; preserve it in native source, resolve conversion explicitly")
    return unicodedata.normalize("NFC", name).casefold()

def validate_members(members):
    require(0 < len(members) <= MAX_FILES, "release file count outside local limit")
    require("SKILL.md" in members, "root SKILL.md is required")
    seen, total = set(), 0
    for name, data in members.items():
        key = portable_name(name)
        require(key not in seen, "case/Unicode-colliding member names")
        seen.add(key)
        require(len(data) <= MAX_MEMBER, f"member exceeds local size limit: {name}")
        total += len(data)
        require(total <= MAX_TOTAL, "release exceeds local total size limit")
        data.decode("utf-8")
    # The active host validator must separately validate YAML and skill semantics.
    require(members["SKILL.md"].startswith(b"---\n") or members["SKILL.md"].startswith(b"---\r\n"),
            "SKILL.md requires a UTF-8 frontmatter opener without BOM")
    return total

def is_alias(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) & 0x400)

def collect(source):
    source = Path(source).absolute()
    require(source.is_dir() and not is_alias(source), "source must be a regular directory, not a link/junction")
    source = source.resolve()
    members, skipped = {}, []
    def walk_error(error):
        raise error
    for current, directories, filenames in os.walk(source, followlinks=False, onerror=walk_error):
        here = Path(current)
        for name in list(directories):
            path = here / name
            require(not is_alias(path), "linked/junction directory cannot enter a release")
            if name == "__pycache__":
                directories.remove(name)
                skipped.append(path.relative_to(source).as_posix()+"/")
            else:
                require(path == source / "skill-expertise", f"unsupported source directory: {path.relative_to(source)}")
        for name in filenames:
            path = here / name
            require(not is_alias(path) and path.is_file(), "release sources must be regular files")
            relative = path.relative_to(source).as_posix()
            if path.suffix in {".pyc", ".pyo"}:
                skipped.append(relative)
                continue
            portable_name(relative)
            require(path.stat().st_size <= MAX_MEMBER, f"member exceeds local size limit: {relative}")
            members[relative] = path.read_bytes()
            require(len(members) <= MAX_FILES and sum(len(v) for v in members.values()) <= MAX_TOTAL,
                    "release exceeds local size/count limits")
    validate_members(members)
    return source, members, sorted(skipped)

def inspect_bytes(data):
    require(len(data) <= MAX_TOTAL + MAX_FILES * 1024, "archive exceeds local compressed-size limit")
    members = {}
    with zipfile.ZipFile(BytesIO(data)) as archive:
        entries = archive.infolist()
        require(len(entries) <= MAX_FILES, "too many archive members")
        total, seen = 0, set()
        for entry in entries:
            key = portable_name(entry.filename)
            require(not entry.is_dir() and not entry.external_attr & 0x10,
                    "directory entries are excluded from this release profile")
            require(entry.filename not in members and key not in seen, "duplicate/colliding archive member")
            seen.add(key)
            require(not entry.flag_bits & 1, "encrypted members are unsupported")
            mode = stat.S_IFMT(entry.external_attr >> 16)
            require(mode in {0, stat.S_IFREG}, "archive links/special files are unsupported")
            require(entry.compress_type in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}, "unsupported compression")
            require(entry.file_size <= MAX_MEMBER, "member exceeds local size limit")
            total += entry.file_size
            require(total <= MAX_TOTAL, "expanded archive exceeds local size limit")
            members[entry.filename] = archive.read(entry)  # CRC verified; never extracted/executed.
    total = validate_members(members)
    return {"profile":"tskill-text-v1", "files":sorted(members), "file_count":len(members),
            "expanded_bytes":total, "sha256":digest(data),
            "validation_scope":"archive shape, paths, encoding and integrity only; host skill validation and uploader acceptance are separate"}

def inspect(path):
    path = Path(path)
    require(path.is_file() and not is_alias(path), "archive must be a regular file")
    require(path.stat().st_size <= MAX_TOTAL + MAX_FILES * 1024, "archive exceeds local size limit")
    return inspect_bytes(path.read_bytes())

def build(source, output, replace=False, expected_sha256=None):
    source, members, skipped = collect(source)
    output = Path(output).absolute()
    require(output.suffix == ".tskill", "output must retain a .tskill filename")
    require(not output.is_symlink() and (not output.exists() or not is_alias(output)), "output cannot be a link/junction")
    output = output.resolve()
    require(not output.is_relative_to(source), "output must be outside the source folder")
    exists = output.exists()
    require(not exists or replace, "output exists; authorized replacement requires --replace and --expected-sha256")
    if exists or expected_sha256 is not None:
        require(replace and isinstance(expected_sha256, str) and re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256),
                "replacement requires the observed SHA-256")
        require(exists and output.is_file() and digest(output.read_bytes()) == expected_sha256.lower(), "output changed or disappeared; reconcile before replacement")
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, date_time=(1980,1,1,0,0,0))
            info.create_system = 0
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, members[name])
    data = buffer.getvalue()
    result = inspect_bytes(data)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".tskill-", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if exists:
            require(output.exists() and not is_alias(output) and digest(output.read_bytes()) == expected_sha256.lower(),
                    "output changed before replacement; reconcile it")
            os.replace(temporary, output)
        else:
            # Atomic create-without-overwrite on filesystems supporting hardlinks.
            os.link(temporary, output)
        require(output.read_bytes() == data, "destination verification failed")
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    result.update(output=str(output), skipped_generated_files=skipped)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check"); check.add_argument("archive")
    make = sub.add_parser("build"); make.add_argument("source"); make.add_argument("output")
    make.add_argument("--replace", action="store_true")
    make.add_argument("--expected-sha256")
    args = parser.parse_args()
    try:
        result = inspect(args.archive) if args.command == "check" else build(args.source,args.output,args.replace,args.expected_sha256)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile, zlib.error) as exc:
        print(json.dumps({"error":str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
