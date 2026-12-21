#!/usr/bin/env python3
"""Validate and normalize a Tableau Scribe evidence ledger."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ARTIFACT_TYPES = {"dashboard_documentation", "datasource_dictionary"}
TARGET_KINDS = {"view", "workbook", "datasource"}
SOURCE_TYPES = {"user_provided", "view_image", "view_metadata", "workbook_metadata", "datasource_metadata", "lineage", "queried_data"}
STATUSES = {"observed", "inferred", "unknown", "conflicted"}
TOP_KEYS = {"artifact_type", "query_authorized", "target", "sources", "records"}
OPTIONAL_TOP_KEYS = {"schema_version", "coverage", "query_authorizations", "summary"}
TARGET_KEYS = {"id", "name", "kind"}
SOURCE_KEYS = {"id", "type", "scope"}
RECORD_KEYS = {"id", "subject", "attribute", "value", "status", "sources", "note"}
SOURCE_EXTRA_KEYS = {"locator", "retrieved_at", "target", "revision", "query", "authorization_id"}


class InputError(ValueError):
    """Raised when a ledger violates the evidence contract."""


def require_text(value: Any, label: str, maximum: int = 500) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{label} must be a non-empty string")
    value = value.strip()
    if len(value) > maximum:
        raise InputError(f"{label} exceeds {maximum} characters")
    return value


def require_keys(item: Any, required: set[str], allowed: set[str], label: str) -> None:
    if not isinstance(item, dict):
        raise InputError(f"{label} must be an object")
    if any(not isinstance(key, str) for key in item):
        raise InputError(f"{label} keys must be strings")
    missing, extra = required - set(item), set(item) - allowed
    if missing:
        raise InputError(f"{label} missing keys: {sorted(missing)}")
    if extra:
        raise InputError(f"{label} has unknown keys: {sorted(extra)}")


def valid_value(value: Any) -> bool:
    def valid_scalar(item: Any) -> bool:
        if isinstance(item, float):
            return math.isfinite(item)
        return isinstance(item, (str, int, bool))
    scalar = value is None or valid_scalar(value)
    sequence = isinstance(value, list) and len(value) <= 20 and all(item is not None and valid_scalar(item) for item in value)
    return scalar or sequence


def require_enum(value: Any, allowed: set[str], label: str) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise InputError(f"{label} must be one of {sorted(allowed)}")
    return value


def validate(payload: Any) -> dict[str, Any]:
    require_keys(payload, TOP_KEYS, TOP_KEYS | OPTIONAL_TOP_KEYS, "input")
    version = require_enum(payload.get("schema_version", "1.0"), {"1.0", "2.0"}, "schema_version")
    artifact_type = require_enum(payload["artifact_type"], ARTIFACT_TYPES, "artifact_type")
    query_authorized = payload["query_authorized"]
    if not isinstance(query_authorized, bool):
        raise InputError("query_authorized must be boolean")

    target_raw = payload["target"]
    require_keys(target_raw, TARGET_KEYS, TARGET_KEYS | {"site_id", "server"}, "target")
    target_id = target_raw["id"]
    if target_id is not None:
        target_id = require_text(target_id, "target.id", 128)
    kind = require_enum(target_raw["kind"], TARGET_KINDS, "target.kind")
    target = {"id": target_id, "name": require_text(target_raw["name"], "target.name"), "kind": kind}
    for key in ("site_id", "server"):
        if key in target_raw:
            target[key] = require_text(target_raw[key], f"target.{key}", 2048) if target_raw[key] is not None else None

    if not isinstance(payload["sources"], list) or not isinstance(payload["records"], list):
        raise InputError("sources and records must be arrays")
    sources, source_ids, source_type_by_id = [], set(), {}
    for index, item in enumerate(payload["sources"]):
        label = f"sources[{index}]"
        require_keys(item, SOURCE_KEYS, SOURCE_KEYS | SOURCE_EXTRA_KEYS, label)
        source_id = require_text(item["id"], f"{label}.id", 128)
        if source_id in source_ids:
            raise InputError(f"duplicate source id: {source_id}")
        source_type = require_enum(item["type"], SOURCE_TYPES, f"{label}.type")
        if source_type == "queried_data" and not query_authorized:
            raise InputError("queried_data source requires query_authorized=true")
        source_ids.add(source_id)
        source_type_by_id[source_id] = source_type
        sources.append({"id": source_id, "type": source_type, "scope": require_text(item["scope"], f"{label}.scope"), **{key: item[key] for key in SOURCE_EXTRA_KEYS if key in item}})

    records, record_ids, claims, referenced_sources = [], set(), set(), set()
    for index, item in enumerate(payload["records"]):
        label = f"records[{index}]"
        require_keys(item, RECORD_KEYS - {"note"}, RECORD_KEYS | {"subject_id"}, label)
        record_id = require_text(item["id"], f"{label}.id", 128)
        if record_id in record_ids:
            raise InputError(f"duplicate record id: {record_id}")
        record_ids.add(record_id)
        subject = require_text(item["subject"], f"{label}.subject")
        attribute = require_text(item["attribute"], f"{label}.attribute")
        subject_id = require_text(item["subject_id"], f"{label}.subject_id", 256) if "subject_id" in item else None
        claim_key = (subject_id if subject_id is not None else subject.casefold(), attribute.casefold())
        if claim_key in claims:
            raise InputError(f"duplicate subject/attribute claim: {subject} / {attribute}")
        claims.add(claim_key)
        status = require_enum(item["status"], STATUSES, f"{label}.status")
        # Keep a single ordered list for calculation inputs in v2 documentation.
        is_dependency_list = (
            version == "2.0"
            and status in {"observed", "inferred"}
            and attribute.casefold() in {"inputs", "dependencies"}
            and isinstance(item["value"], list)
            and all(isinstance(field, str) and field.strip() for field in item["value"])
        )
        if not is_dependency_list and not valid_value(item["value"]):
            raise InputError(f"{label}.value must be a finite scalar or an array of at most 20 finite scalars")
        record_sources = item["sources"]
        if not isinstance(record_sources, list) or any(not isinstance(value, str) for value in record_sources):
            raise InputError(f"{label}.sources must be an array of source IDs")
        record_sources = [require_text(value, f"{label}.sources[]", 128) for value in record_sources]
        if len(set(record_sources)) != len(record_sources):
            raise InputError(f"{label}.sources must not contain duplicates")
        unknown_sources = set(record_sources) - source_ids
        if unknown_sources:
            raise InputError(f"{label} references unknown sources: {sorted(unknown_sources)}")
        note = item.get("note")
        if note is not None:
            note = require_text(note, f"{label}.note")
        if status == "observed" and (item["value"] is None or not record_sources):
            raise InputError(f"{label} observed claims require a value and source")
        if status == "inferred" and (item["value"] is None or not record_sources or not note):
            raise InputError(f"{label} inferred claims require a value, source, and note")
        if status == "unknown" and (item["value"] is not None or record_sources or not note):
            raise InputError(f"{label} unknown claims require null value, no sources, and a note")
        if status == "conflicted" and (item["value"] is not None or len(record_sources) < 2 or not note):
            raise InputError(f"{label} conflicted claims require null value, at least two sources, and a note")
        referenced_sources.update(record_sources)
        records.append({"id": record_id, "subject": subject, "attribute": attribute, "value": item["value"], "status": status, "sources": record_sources, **({"subject_id": subject_id} if subject_id is not None else {}), **({"note": note} if note else {})})

    from ledger_v2 import validate_extended
    extension, coverage_summary = validate_extended(payload, version, target, sources, records)
    receipt = extension.get("coverage", {}).get("receipt")
    if receipt:
        if receipt["outcome"] != "success" and receipt["source_id"] in referenced_sources:
            raise InputError("an unsuccessful inventory receipt cannot support field claims")
        referenced_sources.add(receipt["source_id"])
    unreferenced = source_ids - referenced_sources
    if unreferenced:
        raise InputError(f"unreferenced sources: {sorted(unreferenced)}")
    return {
        "schema_version": version,
        "artifact_type": artifact_type,
        "query_authorized": query_authorized,
        "target": target,
        "sources": sources,
        "records": records,
        **extension,
        "summary": {
            **coverage_summary,
            "records_by_status": {status: sum(item["status"] == status for item in records) for status in sorted(STATUSES)},
            "sources_by_type": {source_type: sum(item["type"] == source_type for item in sources) for source_type in sorted(set(source_type_by_id.values()))},
        },
    }


def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise InputError(f"non-standard JSON number: {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="evidence ledger JSON")
    parser.add_argument("--pretty", action="store_true", help="indent JSON output")
    parser.add_argument("--require-complete", action="store_true", help="exit 1 unless scope is complete with current-schema provenance and no unresolved/conflicted items")
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig") as handle:
            result = validate(json.load(handle, object_pairs_hook=strict_pairs, parse_constant=reject_constant))
        rendered = json.dumps(result, indent=2 if args.pretty else None, sort_keys=True, allow_nan=False)
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(rendered)
    if args.require_complete and result["summary"]["completion_status"] != "complete":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
