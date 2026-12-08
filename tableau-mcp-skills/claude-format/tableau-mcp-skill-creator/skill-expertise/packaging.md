# Packaging

How to build the four deliverables from one source folder, in Step 9.

## Layouts

| Form | Name | Layout | For |
|---|---|---|---|
| Tableau Studio upload | `[Display Name].tskill` | Flat zip: `SKILL.md`, `README.md` and `skill-expertise/` at the root | Uploading to Tableau Studio |
| Claude skill | `[Display Name].skill` | Zip with a root folder `tableau-[name]/` | Saving in Claude from the file card |
| Single file | `[Display Name].md` | SKILL.md followed by one appendix per `skill-expertise/` file | Pasting or reading in one place |
| Git folder | `tableau-[name]/` | A plain copy of the source folder | Git Bash and repos (for example `tableau-mcp-skills/claude-format/`) |

Archive names use the display name exactly, with no " (1)" suffix. Folder names use the kebab `name`.

## Save locations

- If the user's selected folder has a `Reviewed Skills` folder, put `[Display Name].tskill` in its root, and put the `.skill`, the `.md`, the git folder and the Build Report in `Reviewed Skills\[Display Name]\`.
- Otherwise put all of them in `[selected folder]\[Display Name]\`.
- Build in the outputs folder first and copy to the selected folder last.
- Before building into the selected folder, check for existing archives and the git folder. If any exist, confirm replacement first, because the script deletes and replaces them.

## Build script

Run it with Python 3 in the sandbox. Pass the source folder, the display name and the destination folders. It checks the format first and stops on any failure, so nothing broken gets packaged.

```python
import os, re, sys, shutil, zipfile

def skip(name):
    return (name.startswith(".") or name == "__pycache__" or ".backup" in name
            or name.endswith((".bak", "~", ".pyc")))

def files(src):
    out = []
    for root, dirs, names in os.walk(src):
        dirs[:] = [d for d in dirs if not skip(d)]  # prune .git, __pycache__, backups
        for n in sorted(names):
            if skip(n):
                continue  # system, backup and temp files
            out.append(os.path.relpath(os.path.join(root, n), src))
    first = {"SKILL.md": 0, "README.md": 1}
    return sorted(out, key=lambda p: (first.get(p, 2), p))

def delimiter_lines(text):
    return sum(1 for line in text.split("\n") if re.match(r"^---\r?$", line))

def format_check(src):
    problems = []
    for rel in files(src):
        if not rel.endswith(".md"):
            continue
        text = open(os.path.join(src, rel), encoding="utf-8-sig").read()
        want = 2 if rel == "SKILL.md" else 0
        if delimiter_lines(text) != want:
            problems.append(f"{rel}: {delimiter_lines(text)} delimiter lines, expected {want}")
    head = open(os.path.join(src, "SKILL.md"), encoding="utf-8-sig").read().split("\n")[:4]
    if not re.match(r'^name: "tableau-[a-z0-9]+(-[a-z0-9]+)*"\r?$', head[1]):
        problems.append("SKILL.md line 2: name is not a quoted tableau-[kebab] value")
    if re.search(r"claude|anthropic", head[1], re.I):
        problems.append("SKILL.md line 2: name contains a reserved word (claude or anthropic)")
    if re.search(r"[<>]", head[1] + head[2]):
        problems.append("SKILL.md frontmatter: name or description contains < or > (XML tags are rejected)")
    if not re.match(r'^description: ".*"\r?$', head[2]):
        problems.append("SKILL.md line 3: description is not one quoted line")
    elif len(head[2].strip()) - len('description: ""') > 1024:
        problems.append("description is over 1024 characters")
    return problems

def zipdir(dest, src, root=None):
    if os.path.exists(dest):
        os.remove(dest)
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in files(src):
            arc = rel.replace(os.sep, "/")
            z.write(os.path.join(src, rel), f"{root}/{arc}" if root else arc)

FENCE = re.compile(r"^\s*(`{3}|~{3})")  # a code-fence line

def demote(text):
    out, fence = [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,6})(\s.*)$", line)
        out.append("#" * min(6, len(m.group(1)) + 2) + m.group(2) if m else line)
    return "\n".join(out)

NOTE = ("> **Single-file edition.** The supporting files in `skill-expertise/` are included as "
        "appendices at the end of this file. Wherever this skill says to read "
        "`skill-expertise/[file].md`, read the appendix with that name.")

def single_file(src):
    s = open(os.path.join(src, "SKILL.md"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    lines = s.split("\n")
    h1 = next(i for i, l in enumerate(lines) if i > 0 and l.startswith("# "))
    lines[h1 + 1:h1 + 1] = ["", NOTE]
    s = "\n".join(lines).rstrip("\n")
    exp = os.path.join(src, "skill-expertise")
    names = [f for f in sorted(os.listdir(exp)) if f.endswith(".md") and not skip(f)] if os.path.isdir(exp) else []
    names.sort(key=lambda f: (s.find("skill-expertise/" + f) if ("skill-expertise/" + f) in s else 10**9, f))
    parts = [s, "", "# Appendices", ""]
    for f in names:
        body = open(os.path.join(exp, f), encoding="utf-8-sig").read().replace("\r\n", "\n")
        parts += ["***", "", f"## Appendix: `skill-expertise/{f}`", "", demote(body).rstrip("\n"), ""]
    merged = "\n".join(parts).rstrip("\n") + "\n"
    assert delimiter_lines(merged) == 2, "single-file edition must keep exactly 2 delimiter lines"
    return merged

def build(src, display, tskill_dir, skill_dir):
    problems = format_check(src)
    if problems:
        sys.exit("Format check failed:\n" + "\n".join(problems))
    kebab = os.path.basename(os.path.normpath(src))
    os.makedirs(tskill_dir, exist_ok=True)
    os.makedirs(skill_dir, exist_ok=True)
    zipdir(os.path.join(tskill_dir, display + ".tskill"), src)
    zipdir(os.path.join(skill_dir, display + ".skill"), src, root=kebab)
    open(os.path.join(skill_dir, display + ".md"), "w", encoding="utf-8").write(single_file(src))
    dest = os.path.join(skill_dir, kebab)
    if os.path.abspath(dest) != os.path.abspath(src):
        if os.path.exists(dest):
            shutil.rmtree(dest)
        shutil.copytree(src, dest, ignore=lambda d, ns: [n for n in ns if skip(n)])
    print("Built", display)

# Example: build("[outputs]/tableau-[name]", "[Product Name] (Claude)",
#                "[selected]/Reviewed Skills", "[selected]/Reviewed Skills/[Product Name] (Claude)")
```

Name the source folder after the kebab `name`, because the script takes the `.skill` root folder and the git folder name from it.

## Build Report skeleton

```
# [Display Name] - Build Report
## Gates
| Check | Result | Evidence |   (F1-F8, N1-N5, format check)
## Self-grade
Score (raw and after the independence adjustment); every criterion below 5, with the fix applied
## Walkthrough
| Prompt | Should fire? | Fires? | Every call and decision specified? | Gap fixed |
## Reviewer
Verdict; each flag and how it was handled; whether a re-review ran
## Files
Added, changed, removed
## Open items
Partials, questions for the user, tools to re-check in another session
```

## After building

1. Check each archive: unzip and compare it byte for byte with the source folder, and confirm the `.tskill` has no root folder.
2. Present the `.tskill` and `.skill` with present_files.
3. Tell the user that the `.skill` card can save the skill in Claude (if their org allows it), and that the `.tskill` is for Tableau Studio upload. Report the files as sent, not saved.
4. Use save_skill only when SKILL.md is the only file. With reference files, the `.skill` carries everything.
