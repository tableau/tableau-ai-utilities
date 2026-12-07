# Codex Skill Creator — 3.0.0

Create or revise a focused Codex skill while preserving user intent, supported runtime behavior and existing artifact identity. Output is selected from the task: native Codex folder or uploader-compatible .tskill package.

## Examples

- Create a small native skill for this writing workflow; do not install it.
- Improve this .tskill, keep its filename, and validate the packaged result.
- Refactor this native skill while preserving its assets and explicit-only invocation policy.
- Add a tested helper for a genuinely reusable transformation.

This is an authoring workflow, not a substitute for executing or grading a skill. Requested grading stays in a separate review report. Source edits do not implicitly authorize installation, publication, Git push, or external account changes.

## Included resources

| File | Purpose |
|---|---|
| SKILL.md | Target selection, scoped authoring, validation and delivery |
| skill-expertise/packaging.md | Native versus text-only release profiles and conversion limits |
| skill-expertise/validation.md | Proportionate behavioral checks and maintenance scenarios |
| skill-expertise/package_tskill.py | Optional deterministic .tskill builder/checker; standard library only |
| skill-expertise/test_package_tskill.py | Package integrity, forbidden resources, malformed archives and replacement regressions |

A small skill created by this workflow need not include these resources. They support this creator's reusable packaging capability; they are not a template to copy into every skill.

## Packaging and validation

For native outputs, retain supported scripts/references/assets and optional agents/openai.yaml. For the conservative uploader profile, keep root SKILL.md, optional README.md and only flat .md/.py/.txt expertise files. Required policies or binary assets must not be silently dropped during conversion.

Use the active host's skill validator plus focused behavior checks. For this creator's helper, run the following from its unpacked package directory, using a discovered Python 3.10+ executable:

```text
python -m unittest discover -s skill-expertise -p "test_*.py" -v
```

For build/check command templates, see [packaging.md](skill-expertise/packaging.md). Package validation does not establish native runtime compatibility or marketplace acceptance. Installation is a separate user-authorized operation through the host's supported workflow; saving a .tskill does not install it.

## Changes from 2.0

Removed the universal flat-folder requirement and clarified task-based selection. Added loss-aware conversion, source/destination conflict checks, a tested text-only packager, stronger invocation-policy preservation, explicit unknown write outcomes and proportional validation. Original names and supported settings are preserved by default.

No license is asserted by this update; preserve any upstream license and establish redistribution rights separately when publishing is requested.
