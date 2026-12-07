# Target-specific packaging

## Selection and preservation

Choose from the task, not the creator's own distribution format. An existing .tskill update retains its filename and format. An explicit native Codex request retains supported native structure. If both outputs are requested, keep native source authoritative and create a separate compatible staging folder; never mutate native source merely to make it fit the uploader. With no format signal, create a native draft in the authorized workspace and disclose that choice; do not install it automatically.

Native Codex supports a SKILL.md plus optional scripts, references, assets and agents/openai.yaml. Invocation policy and tool dependencies can live in that YAML. Read the active host's supported schema when modifying it; copying a template over the whole file can discard settings. The bundled initializer may generate optional metadata, so inspect its output before publishing a release.

Official reference checked 2026-12-07: [Build skills](https://developers.openai.com/codex/skills). Host instructions and actual validator behavior take precedence over cached examples. The uploader profile below is a conservative compatibility convention based on observed uploads, not the native Codex specification or a claim about every .tskill consumer.

## Conservative uploader profile: tskill-text-v1

- A ZIP archive named with the original .tskill filename.
- Root SKILL.md; optional root README.md when packaging/use instructions are useful.
- Optional flat skill-expertise/ files with lowercase .md, .py or .txt extensions only. No nested folders, directory entries, caches, compiled bytecode, JSON/YAML files or binary assets.
- Use UTF-8 text. SKILL.md starts with YAML frontmatter; use a quoted single-line description for portable releases. Use *** for body dividers; frontmatter example delimiters belong inside fences, not as live body delimiters.
- A JSON fixture can be stored as JSON text in .txt, but update every reference/parser path and retest. Renaming a binary or YAML policy to .txt does not preserve its runtime semantics.
- Keep canonical skill name unchanged. The staged install folder should match it; the archive has SKILL.md at its root, with no extra enclosing folder. The existing artifact filename may differ due to a user's explicit naming choice.

Do not silently omit unsupported resources. If the skill requires images, nested code packages, native invocation policy or a tool-dependency configuration, preserve the native package and explain the concrete incompatibility. A separate uploader edition requires a reviewed supported alternative or the user's decision about lost functionality. Do not claim that a prose "explicit only" rule replaces host invocation policy.

## Build and check helper

Use Python 3.10+ discovered from the active environment. Resolve package_tskill.py relative to this loaded skill. The examples below are command templates; substitute actual absolute paths and an observed hash.

```text
python <helper> build <compatible-staging-folder> <original-name.tskill>
python <helper> check <original-name.tskill>
python <helper> build <compatible-staging-folder> <original-name.tskill> --replace --expected-sha256 <observed-old-hash>
```

The helper scans the whole staging folder. Unsupported resources or directories cause an error instead of being dropped; only __pycache__ and .pyc/.pyo are explicitly skipped and reported. Symlinks/junctions/special files are rejected for a self-contained release; this is a packaging restriction, not a statement about native Codex loading support.

Local protective limits are 500 files, 10 MiB per member and 50 MiB expanded total. These are helper limits, not published uploader limits. A larger legitimate package needs a reviewed packaging adjustment, not a claim the service rejected it. Files must have portable names and no traversal/absolute paths, Windows reserved names, control characters, case/Unicode collisions or encrypted members.

Build validates all source bytes before writing, uses sorted members and fixed ZIP timestamps, then reopens the archive. Output must be outside the staging folder. New output is published without overwrite using a same-filesystem hardlink; unsupported filesystems produce an error. An authorized replacement requires both --replace and the observed destination SHA-256. The helper rechecks it immediately before replacing, then verifies the destination bytes. This is a best-effort conflict guard, not an atomic compare-and-swap against concurrent writers; reconcile external edits rather than racing them.

Keep a known-good backup outside the package before replacement. Do not grant --replace because a file happens to exist; use actual user authorization. Never publish a new artifact as if it updated the original persistent item. Success returns a JSON file manifest/hash; failures return JSON errors on stderr with exit 2. The helper never extracts archive members or executes code.

## Final delivery checks

Run the host validator and focused behavior tests separately. Inspect the final member list and exact destination hash; check relative links and script imports after any relocation. Extract a newly built, already path-validated package into isolated scratch only when needed to test packaging independence. Do not extract or execute arbitrary uploaded archives blindly.

For native output, keep required assets and supported metadata in their normal paths. For .tskill, inspect the ZIP itself, not just the folder beside it. Report native validation, package-profile validation, behavior tests and actual upload/install results as different evidence levels. A locally valid archive does not prove marketplace acceptance or installation.
