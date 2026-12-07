#!/usr/bin/env python3
"""Validate an exported TableauQuest state document."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


MODES = {"single", "campaign", "field"}
DEPTHS = {"blitz": (3, 5), "quick": (6, 10), "standard": (15, 20), "deep": (30, None)}
EXPERIENCE = {"beginner", "intermediate", "advanced", "expert"}
TRAITS = {
    "risk": {"reckless", "impatient", "cautious", "balanced"},
    "governance": {"low", "medium", "high"},
    "empathy": {"low", "medium", "high"},
    "evidence": {"weak", "moderate", "strong"},
    "repair": {"avoids", "partial", "consistent"},
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def enum(value: Any, choices, label: str) -> str:
    require(isinstance(value, str) and value in choices, f"invalid {label}")
    return value


def validate(state: dict[str, Any]) -> dict[str, Any]:
    require(isinstance(state, dict), "state must be an object")
    version = state.get('schema_version', '1.0')
    enum(version, {'1.0', '2.0', '3.0'}, 'schema_version')
    if version == '3.0':
        from quest_state_v3 import validate_current
        return validate_current(state)
    enum(state.get("mode"), MODES, "mode")
    depth = enum(state.get("depth"), DEPTHS, 'depth')
    require(isinstance(state.get("lite"), bool), "lite must be boolean")
    require(not (state["mode"] == "campaign" and state["lite"]), "campaign and lite are incompatible")
    enum(state.get("experience"), EXPERIENCE, "experience")
    for key in ("tone", "focus", "audience", "current_beat"):
        require(isinstance(state.get(key), str) and state[key].strip(), f"{key} is required")
    decisions = state.get("decision_count")
    require(isinstance(decisions, int) and not isinstance(decisions, bool) and decisions >= 0,
            "decision_count must be a non-negative integer")
    if version == '2.0':
        enum(state.get('status'), {'active', 'completed', 'stopped'}, 'status')
        require('ended' not in state, 'use status instead of ended in version 2.0')
        require(isinstance(state.get('campaign_phase'), str), 'campaign_phase must be a string')
        for key in ('capabilities', 'constraints', 'decision_history'):
            require(isinstance(state.get(key), list) and all(isinstance(item, str) for item in state[key]), f'{key} must be strings')
        require(len(state['decision_history']) == decisions, 'decision_history count must match decision_count')
        stakeholders = state.get('stakeholders')
        require(isinstance(stakeholders, list), 'stakeholders must be an array')
        for item in stakeholders:
            require(isinstance(item, dict) and all(isinstance(item.get(key), str) and item[key].strip()
                    for key in ('name', 'incentive', 'trust')), 'stakeholders need name, incentive, and trust')
        if state['mode'] == 'campaign':
            require(bool(state['campaign_phase'].strip()), 'campaign phase required')
        completed = state['status'] == 'completed'
    else:
        require(isinstance(state.get("ended"), bool), "ended must be boolean")
        completed = state['ended']
    scars, deferred = state.get("scars"), state.get("deferred_consequences")
    require(isinstance(scars, list) and all(isinstance(item, str) for item in scars), "scars must be strings")
    require(isinstance(deferred, list) and len(deferred) <= 3, "deferred_consequences must contain at most 3 items")
    require(all(isinstance(item, dict) and isinstance(item.get("summary"), str) and
                isinstance(item.get("trigger_decision"), int) and not isinstance(item.get("trigger_decision"), bool)
                and item["trigger_decision"] >= 0 for item in deferred),
            "each deferred consequence needs summary and trigger_decision")
    traits = state.get("judgment_signals")
    require(isinstance(traits, dict), "judgment_signals must be an object")
    for key, allowed in TRAITS.items():
        enum(traits.get(key), allowed, f"judgment signal: {key}")
    minimum, maximum = DEPTHS[depth]
    if completed:
        require(decisions >= minimum, "completed scenario ended before its depth minimum")
        if maximum is not None:
            require(decisions <= maximum, "completed scenario exceeded its depth range")
    return {"valid": True, "schema_version": version, "continuity_complete": False,
            "minimum_decisions": minimum, "maximum_decisions": maximum,
            "warnings": ["Legacy state cannot establish full scene/choice/evidence continuity. Confirm missing context; migrate without inventing prior choices."]}


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"non-standard JSON number: {value}")


def load_state(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=strict_pairs, parse_constant=reject_constant)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path)
    parser.add_argument("--previous", type=Path, help="also check a same-scenario version-3 transition")
    parser.add_argument("--require-continuity", action="store_true", help="exit 1 for valid legacy state lacking current continuity fields")
    args = parser.parse_args()
    try:
        state = load_state(args.state)
        result = validate(state)
        if args.previous:
            from quest_state_v3 import validate_transition
            result["transition"] = validate_transition(load_state(args.previous), state)
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    if args.require_continuity and not result["continuity_complete"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
