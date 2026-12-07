# TableauQuest for Codex

TableauQuest is a choice-driven simulation skill that teaches Tableau judgment through realistic technical and organizational consequences.

Created by [Adam Mico](https://www.linkedin.com/in/adammico/).

## Features

- Single scenarios, campaigns, and Field Quests.
- Blitz through Deep session lengths.
- Consequence-driven choices without obvious correct answers.
- Tableau-realistic constraints spanning performance, governance, metrics, reliability, security, UX, and organizational trust.
- Optional, consented read-only grounding through a connected Tableau MCP server.
- Text-only pixel-art endings and a judgment-based Sparkle evaluation.

## Requirements

- Codex.
- Optional Tableau MCP connection for live-grounded Field Quests.

The skill runs fully with fictional scenarios when no Tableau connection is available.

## Example prompts

```text
Use $tableau-quest to start a quick Tableau adventure.
```

```text
Start TableauQuest in noir mode. I am an advanced developer and want a metric-conflict scenario.
```

```text
Use $tableau-quest for a Field Quest based on my Tableau project. Anonymize all people and keep the scan read-only.
```

## Package contents

- `SKILL.md` — Codex entrypoint and gameplay contract.
- `skill-expertise/scenario-design.md` — scenario archetypes, realism, choices, and calibration.
- `skill-expertise/tableau-grounding.md` — consent, MCP discovery, evidence semantics, and privacy.
- `skill-expertise/state-and-endings.md` — state, campaigns, interruptions, Sparkle, and endings.
- `skill-expertise/validate_state.py` — validator for exported/restored quest state.
- `skill-expertise/quest_state_v3.py` — current continuity and same-scenario transition checks.
- `skill-expertise/state-contract.md` — versioned state fields, migration, and CLI semantics.
- `skill-expertise/example-state.txt` — fictional opening-state fixture.
- `skill-expertise/playtest-cases.md` — realistic maintenance checks for play and recovery.
- `skill-expertise/test_validate_state.py` — validator unit tests.
- `skill-expertise/test_state_v3.py` — current state, transition, and CLI regression tests.

## Safety and privacy

Field Quest uses only the minimum read-only metadata needed. It does not place real owners into fictional negative roles, expose raw responses, or modify Tableau content. It distinguishes observed site facts from fictional story details.

## State

Quest state remains in the current conversation by default. The skill does not automatically write memory or files. Users may explicitly export structured state and validate it with:

```bash
python skill-expertise/validate_state.py state.json --require-continuity
```

## Validation status

Version 3.0.1 preserves exact pending choices, scene facts/provenance, causal history, scars, deferred events, and endings. Old versions remain readable with continuity warnings; missing context is never automatically invented. Pause/stop/export are not player decisions. Depth ranges are pacing targets for current-format saves.

Local package/unit tests verify structure and state invariants. Fictional forward checks need no Tableau connection. Live Field Quest grounding requires consent and a supported connection; neither is established by a saved state. The helper cannot judge narrative quality, consent authenticity, Tableau truth, or whether a Sparkle rating is deserved.

Run `python -m unittest discover -s skill-expertise -v` and the active Codex skill validator before packaging. Python 3.10+ and the standard library suffice for local checks. Resolve helper paths relative to the installed skill, not an assumed current directory. Exit 0 means structural success, 1 means legacy continuity incomplete when required, and 2 means invalid input/transition or file error.

The `.tskill` distribution is a ZIP archive with `SKILL.md` at the root. Keep the entire package together when installing through the supported skill workflow. No live Tableau changes, automatic memories, or generated images are performed by the helpers.

Release check for 3.0.1: 45 local tests passed on Windows/Python 3.12.16. An independent scripted fictional review exercised intake, choice clarification, natural-language selection, pause/resume, and direct-help exit; targeted helper probes checked the resulting contract corrections. This is source/helper evidence, not a connected Field Quest test, long-campaign benchmark, proof of learning outcomes, or cross-platform certification.

## License

No license is asserted by this conversion. Add one only if you have the right to do so.
