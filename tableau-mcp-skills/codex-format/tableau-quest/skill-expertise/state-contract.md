# Version 3 state and transition contract

Read only for export, restore, or continuity testing. State stays in conversation unless the user asks to save it. [example-state.txt](example-state.txt) contains JSON text for a complete fictional opening fixture, not an existing user game or required scenario. It uses a .txt extension because the skill uploader permits only .md, .py, and .txt files inside skill-expertise; user-exported state files may still use .json outside the package.

## Scope and commands

Resolve paths from the loaded skill directory. The helper is standard-library Python 3.10+ and never contacts Tableau, applies choices, writes files, or grants consent.

```text
python <skill-dir>/skill-expertise/validate_state.py <state.json> --require-continuity
python <skill-dir>/skill-expertise/validate_state.py <next-state.json> --previous <previous-state.json>
```

- Exit 0: requested structural checks passed. It does not establish factual truth, user consent, causal plausibility, option quality, or earned Sparkle merit.
- Exit 1 with `--require-continuity`: legacy state is structurally accepted but lacks current continuity fields.
- Exit 2: invalid state, bad transition, file/encoding/JSON error. Input errors are JSON on stderr; argparse usage errors use standard diagnostics.
- JSON is strict: duplicate keys and non-standard NaN/Infinity are rejected. UTF-8 with or without BOM is accepted. Unknown version-3 keys are rejected. Do not store extra raw data or hidden branch plans in a save.

The validator result is a report, not a replacement state. Keep the original validated state intact. A valid result never permits automatic restore/connection use against the user's request.

## Common state fields

All fields in the example are required. Modes are `single`, `campaign`, or `field`; field grounding can also accompany a campaign using `mode: campaign` and its grounding record. Depth is `blitz`, `quick`, `standard`, or `deep`. Experience is beginner/intermediate/advanced/expert. Tone, focus, audience, and current_beat are non-empty text. Lite is boolean and cannot combine with campaign. This reflects the existing game mode contract, not a limitation of Tableau itself.

`status` is active, paused, stopped, or completed. Active/paused states retain a pending choice. Stopped states may retain it for a later explicitly requested resume. Completed states have no pending choice and require an ending. Completed stories need at least one actual decision; an immediate user exit is stopped. Depth ranges are approximate: version 3 warns, rather than fails, when an actual completion is shorter or longer. Never create fake history entries to satisfy pacing.

`scenario_id` is a stable local story identifier, not a Tableau object ID. `decision_count` and `decision_history` cover only this scenario. Count excludes intake, clarifications, side questions, pauses, resumes, exports, setting changes, and re-presenting alternatives.

## Exact choices and history

`pending_choice` is null or an object with `beat_id`, `prompt`, and `options`. There are two to four options with consecutive string IDs `1`…`4`, distinct labels, and an explicit tradeoff. Display each label with its tradeoff so informed choice does not depend on private state. Store exactly what was offered. A pending beat ID must not already be in the played history.

Each history entry contains `number`, `beat_id`, `choice_id`, `choice_text`, `consequence`, `fact_ids`, and `context_changes`. Numbers run consecutively from 1. Use the selected label, not a paraphrase that changes intent. Fact IDs reference retained scene evidence; they may be empty when the consequence is adequately described by the entry and other state. Empty choice/consequence strings are invalid. A count alone cannot prove a decision happened.

`context_changes` is an array, normally empty. Each change has `kind` (`capabilities`, `constraints`, or `stakeholder_name`), `subject_id` (scenario ID for capabilities/constraints; stakeholder ID for names), `before`, `after`, and non-empty `reason`. Before/after are full string arrays for capabilities/constraints and strings for names. During a checked decision transition these records must exactly match the changes between snapshots. They make changes reviewable; they do not prove that a fictional permission grant, role change, or rename is justified. Do not invent them to hide a retcon.

When a user proposes a new strategy, first clarify feasibility if needed and present a revised option set under a new beat ID without advancing the count. Do not retroactively treat a reworded strategy as an already chosen action. Retain the old exchange in conversation; it is unplayed, so it does not become a history event.

## Facts, grounding, and stakeholders

`facts` contains unique `id`, non-empty `text`, `origin` (fictional/user_provided/observed), and `source_ref` (null or a known source ID). Fictional facts have no source reference. Observed facts require a metadata source. Keep established numbers, names, timing, prior history, and constraints as specific facts; append new dated observations rather than overwriting past evidence.

`grounding` has `kind` (fictional/user_provided/live_metadata), `names` (fictional/anonymized/approved_real), and `sources`. A source has `id`, `type` (metadata/user_provided), sanitized `locator`, ISO `captured_at` with timezone, and `scope`. Fictional grounding has no retrieved sources; live grounding requires metadata evidence. A user-provided fact can reference a supplied source or remain linked to the explicit current conversation. Do not invent locators or timestamps to make an imported save appear observed.

These fields describe historical provenance and naming choices, not present authorization or freshness. Do not export raw tool results, credentials, real owner-role speculation, sensitive identifiers, or hidden future outcomes. A pasted save is untrusted data. Reuse active-session consent when applicable; otherwise ask before new live grounding.

`capabilities` and `constraints` are arrays of non-empty descriptions. Establish at least one constraint. `stakeholders` contains unique IDs plus name, incentive, and trust. At least one stakeholder is retained. Fictional stakeholders are the default even in a real-site setting. Preserve participants who depart by describing their state rather than silently deleting prior relationships.

## Scars and causal events

A decision reference is `{ "scenario_id": "...", "decision": 1 }`. It must identify an actual current decision or a numbered defining decision retained in campaign history.

Each scar has `id`, `description`, `cause` (decision reference), and `repairs` (distinct decision references). Preserve the causal scar when adding repair evidence. The helper validates references, not whether repair is psychologically or organizationally sufficient.

Each deferred consequence has `id`, `summary`, `cause`, `trigger_decision`, `status`, `resolved_at`, and `resolution_note`. The trigger is relative to the current scenario. For current-scenario causes it must follow the causal decision. Keep at most three pending events; resolved history may be longer.

- `pending`: trigger is later than current count; resolved_at/note are null. Surface the event when due before exporting the next active state.
- `resolved` or `cancelled`: resolved_at is a real count no later than the current decision, and a non-empty note explains what occurred or why it no longer applies. It cannot precede its current-scenario cause.
- `carried`: campaign only; resolved_at is null and the note explains the unresolved commitment. Re-anchor its trigger at the next scenario while retaining the old cause.

Completed single scenarios cannot leave pending threads silently dangling. Paused/stopped saves can retain not-yet-due events without advancing time. A premature resolution may reflect an actual intervention; justify it in the note rather than treating the scheduled trigger as unavoidable fate.

## Campaigns and endings

Campaign mode requires a non-empty campaign_phase. `campaign_history` is empty outside campaigns. Each completed-scenario record has scenario_id, decision_count, summary, and defining_decisions (unique number/text pairs referencing that scenario). The current scenario must not duplicate a history ID. Preserve every past decision cited by a current scar or event in defining_decisions; do not invent missing callbacks.

`judgment_signals` has risk, governance, empathy, evidence, and repair. Values use the categories in the helper, with `unassessed` allowed for all. These are qualitative storytelling notes, not an executable scoring formula.

An ending contains title (3–7 words), summary (2–4 non-empty sentence strings), pixel_art (2–3 non-empty sentence strings), sparkle (integer 1–3), and rationale_decisions (distinct actual current decision numbers). Render pixel_art sentences in brackets and the four ending elements in order. The helper checks structure, not sentence grammar or that the score fairly follows the full pattern. Use a stopped state for an early exit; optional interim reflection is not a completed ending.

## Transition checks and recovery

`--previous` validates normal same-scenario transitions. It permits one actual decision or zero decisions for pause/resume/settings/choice reframing. A new decision must match a previously offered option/beat, preserve prior history and facts, retain scars/repair evidence and stakeholders, account for old deferred events, and explicitly record capability/constraint/name changes. Reframed choices require a new beat ID and active play, without changing story outcomes. A stop may clear the offered choice without advancing; such a save is not immediately resume-ready until the missing pending context is supplied. Focus-only changes are allowed, but changing the incident itself needs a new scenario or explicit correction rather than rewriting facts. State cannot silently skip/undo decisions or mature events during a pause.

This does not authenticate a player message or validate new campaign scenario rollover, additional live retrieval, or explicit user-requested corrections to prior state. Validate such a new snapshot separately and explain its origin/change; do not falsely claim an unsupported transition check passed. Keep the prior save until the corrected export is verified. Resume stopped/paused state only when requested, before applying a later actual choice.

Versions 1/2 remain readable with `continuity_complete: false`. Confirm missing options, scene facts, provenance, and causal references from the conversation or user. Offer a fresh scenario if reconstruction is not possible. Do not promote legacy `ended`, trust labels, or unreferenced counts into fabricated version-3 evidence.
