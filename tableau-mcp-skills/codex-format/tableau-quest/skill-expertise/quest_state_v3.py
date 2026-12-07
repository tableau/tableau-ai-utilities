"""Structural continuity checks, not a narrator, consent store, or score oracle."""
from __future__ import annotations

import datetime as dt
from typing import Any

ROOT_KEYS = set("schema_version status mode depth lite experience tone focus audience current_beat scenario_id decision_count decision_history capabilities constraints stakeholders facts grounding scars deferred_consequences judgment_signals pending_choice campaign_phase campaign_history ending".split())
DEPTHS = {"blitz": (3, 5), "quick": (6, 10), "standard": (15, 20), "deep": (30, None)}
TRAITS = {"risk": {"reckless", "impatient", "cautious", "balanced", "unassessed"},
          "governance": {"low", "medium", "high", "unassessed"}, "empathy": {"low", "medium", "high", "unassessed"},
          "evidence": {"weak", "moderate", "strong", "unassessed"}, "repair": {"avoids", "partial", "consistent", "unassessed"}}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def obj(value, fields, label):
    require(isinstance(value, dict), f"{label} must be an object")
    require(set(value) == set(fields), f"{label} must contain exactly: {', '.join(sorted(fields))}")


def text(value, label, allow_empty=False):
    require(isinstance(value, str) and (allow_empty or bool(value.strip())), f"{label} must be text{' (non-empty)' if not allow_empty else ''}")
    return value


def integer(value, label, minimum=0):
    require(isinstance(value, int) and not isinstance(value, bool) and value >= minimum, f"{label} must be an integer >= {minimum}")
    return value


def enum(value, allowed, label):
    require(isinstance(value, str) and value in allowed, f"invalid {label}")
    return value


def array(value, label):
    require(isinstance(value, list), f"{label} must be an array")
    return value


def strings(value, label):
    for item in array(value, label):
        text(item, label + " item")


def unique_id(item, seen, label):
    identifier = text(item, label)
    require(identifier == identifier.strip(), f"{label} may not have surrounding whitespace")
    require(identifier not in seen, f"duplicate {label}: {identifier}")
    seen.add(identifier)
    return identifier


def validate_current(state: Any) -> dict[str, Any]:
    obj(state, ROOT_KEYS, "state")
    require(state["schema_version"] == "3.0", "expected schema_version 3.0")
    status = enum(state["status"], {"active", "paused", "stopped", "completed"}, "status")
    mode = enum(state["mode"], {"single", "campaign", "field"}, "mode")
    depth = enum(state["depth"], DEPTHS, "depth")
    enum(state["experience"], {"beginner", "intermediate", "advanced", "expert"}, "experience")
    require(isinstance(state["lite"], bool), "lite must be boolean")
    require(not (mode == "campaign" and state["lite"]), "campaign and lite are incompatible")
    for key in ("tone", "focus", "audience", "current_beat", "scenario_id"):
        text(state[key], key)
    text(state["campaign_phase"], "campaign_phase", allow_empty=mode != "campaign")
    strings(state["capabilities"], "capabilities")
    strings(state["constraints"], "constraints")
    require(bool(state["constraints"]), "establish at least one scenario constraint")
    decisions = integer(state["decision_count"], "decision_count")

    history = array(state["decision_history"], "decision_history")
    require(len(history) == decisions, "decision_history count must match decision_count")
    beats = set()
    for number, event in enumerate(history, 1):
        obj(event, {"number", "beat_id", "choice_id", "choice_text", "consequence", "fact_ids", "context_changes"}, "history event")
        require(integer(event["number"], "history.number", 1) == number, "decision numbers must be contiguous from 1")
        unique_id(event["beat_id"], beats, "history beat_id")
        enum(event["choice_id"], {"1", "2", "3", "4"}, "history choice_id")
        text(event["choice_text"], "choice_text")
        text(event["consequence"], "consequence")
        strings(event["fact_ids"], "fact_ids")
        changes_seen = set()
        for change in array(event["context_changes"], "context_changes"):
            obj(change, {"kind", "subject_id", "before", "after", "reason"}, "context change")
            kind = enum(change["kind"], {"capabilities", "constraints", "stakeholder_name"}, "context change kind")
            subject = text(change["subject_id"], "context change subject_id")
            require((kind, subject) not in changes_seen, "duplicate context change")
            changes_seen.add((kind, subject))
            text(change["reason"], "context change reason")
            if kind in {"capabilities", "constraints"}:
                require(subject == state["scenario_id"], "scenario context change needs current scenario ID")
                strings(change["before"], "context before")
                strings(change["after"], "context after")
            else:
                text(change["before"], "stakeholder name before")
                text(change["after"], "stakeholder name after")
            require(change["before"] != change["after"], "context change must describe a real difference")

    prior_counts = {}
    prior_evidence = {}
    for prior in array(state["campaign_history"], "campaign_history"):
        obj(prior, {"scenario_id", "decision_count", "summary", "defining_decisions"}, "campaign history item")
        sid = text(prior["scenario_id"], "prior scenario_id")
        require(sid != state["scenario_id"] and sid not in prior_counts, "campaign scenario IDs must be unique and exclude the current scenario")
        prior_counts[sid] = integer(prior["decision_count"], "prior decision_count", 1)
        text(prior["summary"], "prior summary")
        cited = set()
        for decision in array(prior["defining_decisions"], "defining_decisions"):
            obj(decision, {"number", "text"}, "defining decision")
            n = integer(decision["number"], "defining decision number", 1)
            require(n <= prior_counts[sid] and n not in cited, "invalid/duplicate defining decision")
            text(decision["text"], "defining decision text")
            cited.add(n)
        require(bool(cited), "campaign summary needs actual defining decisions")
        prior_evidence[sid] = cited
    require(mode == "campaign" or not prior_counts, "campaign_history is only for campaign mode")

    def decision_ref(ref):
        obj(ref, {"scenario_id", "decision"}, "decision reference")
        sid = text(ref["scenario_id"], "reference scenario_id")
        number = integer(ref["decision"], "referenced decision", 1)
        if sid == state["scenario_id"]:
            require(number <= decisions, "reference points to an unmade decision")
        else:
            require(sid in prior_evidence and number in prior_evidence[sid], "reference needs retained campaign decision evidence")

    grounding = state["grounding"]
    obj(grounding, {"kind", "names", "sources"}, "grounding")
    ground_kind = enum(grounding["kind"], {"fictional", "user_provided", "live_metadata"}, "grounding.kind")
    enum(grounding["names"], {"fictional", "anonymized", "approved_real"}, "grounding.names")
    sources = {}
    for source in array(grounding["sources"], "grounding.sources"):
        obj(source, {"id", "type", "locator", "captured_at", "scope"}, "grounding source")
        sid = text(source["id"], "source ID")
        require(sid not in sources, "duplicate source ID")
        enum(source["type"], {"user_provided", "metadata"}, "source.type")
        text(source["locator"], "source.locator")
        text(source["scope"], "source.scope")
        stamp = text(source["captured_at"], "source.captured_at")
        try:
            parsed = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            require(parsed.tzinfo is not None and parsed.utcoffset() is not None, "source timestamp needs timezone")
        except ValueError as exc:
            raise ValueError("source.captured_at must be an ISO datetime with timezone") from exc
        sources[sid] = source
    require(ground_kind != "fictional" or not sources, "fictional grounding cannot claim retrieved sources")
    require(ground_kind != "live_metadata" or any(s["type"] == "metadata" for s in sources.values()), "live grounding requires metadata evidence")
    require(ground_kind == "live_metadata" or not any(s["type"] == "metadata" for s in sources.values()), "metadata evidence requires live_metadata grounding")

    facts = set()
    for fact in array(state["facts"], "facts"):
        obj(fact, {"id", "text", "origin", "source_ref"}, "fact")
        unique_id(fact["id"], facts, "fact ID")
        text(fact["text"], "fact text")
        origin = enum(fact["origin"], {"fictional", "user_provided", "observed"}, "fact origin")
        ref = fact["source_ref"]
        require(ref is None or isinstance(ref, str) and ref in sources, "unknown fact source reference")
        require(origin != "fictional" or ref is None, "fictional additions must not claim a source")
        require(origin != "observed" or ref in sources and sources[ref]["type"] == "metadata", "observed fact requires metadata evidence")
    require(bool(facts), "retain established scene facts before exporting")
    for event in history:
        require(len(event["fact_ids"]) == len(set(event["fact_ids"])) and set(event["fact_ids"]) <= facts, "history fact references must be unique and known")

    stakeholders = set()
    for person in array(state["stakeholders"], "stakeholders"):
        obj(person, {"id", "name", "incentive", "trust"}, "stakeholder")
        unique_id(person["id"], stakeholders, "stakeholder ID")
        for key in ("name", "incentive", "trust"):
            text(person[key], "stakeholder." + key)
    require(bool(stakeholders), "retain at least one scenario stakeholder")
    for event in history:
        for change in event["context_changes"]:
            if change["kind"] == "stakeholder_name":
                require(change["subject_id"] in stakeholders, "context change references unknown stakeholder")

    scars = set()
    for scar in array(state["scars"], "scars"):
        obj(scar, {"id", "description", "cause", "repairs"}, "scar")
        unique_id(scar["id"], scars, "scar ID")
        text(scar["description"], "scar description")
        decision_ref(scar["cause"])
        repairs = array(scar["repairs"], "scar repairs")
        for repair in repairs:
            decision_ref(repair)
        require(len({(r['scenario_id'], r['decision']) for r in repairs}) == len(repairs), "duplicate scar repair evidence")

    deferred_ids = set()
    pending_count = 0
    for deferred in array(state["deferred_consequences"], "deferred_consequences"):
        obj(deferred, {"id", "summary", "cause", "trigger_decision", "status", "resolved_at", "resolution_note"}, "deferred consequence")
        unique_id(deferred["id"], deferred_ids, "deferred ID")
        text(deferred["summary"], "deferred summary")
        decision_ref(deferred["cause"])
        trigger = integer(deferred["trigger_decision"], "trigger_decision", 1)
        if deferred["cause"]["scenario_id"] == state["scenario_id"]:
            require(trigger > deferred["cause"]["decision"], "deferred trigger must follow its causal decision")
        phase = enum(deferred["status"], {"pending", "resolved", "cancelled", "carried"}, "deferred status")
        if phase == "pending":
            pending_count += 1
            require(trigger > decisions, "overdue pending consequence: surface or explicitly resolve it")
            require(deferred["resolved_at"] is None and deferred["resolution_note"] is None, "pending consequence cannot already be resolved")
            require(status != "completed", "completed scenario cannot silently abandon pending consequences")
        else:
            text(deferred["resolution_note"], "resolution_note")
            if phase == "carried":
                require(mode == "campaign", "only campaigns carry consequences to another scenario")
                require(deferred["resolved_at"] is None, "carried consequence is not resolved")
            else:
                when = integer(deferred["resolved_at"], "resolved_at")
                require(when <= decisions, "resolution references a future decision")
                if deferred["cause"]["scenario_id"] == state["scenario_id"]:
                    require(when >= deferred["cause"]["decision"], "resolution precedes its cause")
    require(pending_count <= 3, "keep at most three pending consequences")

    traits = state["judgment_signals"]
    obj(traits, TRAITS, "judgment_signals")
    for key, choices in TRAITS.items():
        enum(traits[key], choices, "judgment signal " + key)

    pending = state["pending_choice"]
    if pending is not None:
        obj(pending, {"beat_id", "prompt", "options"}, "pending_choice")
        require(text(pending["beat_id"], "pending beat_id") not in beats, "pending beat has already been played")
        text(pending["prompt"], "pending prompt")
        options = array(pending["options"], "pending options")
        require(2 <= len(options) <= 4, "offer two to four options")
        labels = set()
        for index, option in enumerate(options, 1):
            obj(option, {"id", "label", "tradeoff"}, "option")
            require(option["id"] == str(index), "option IDs must be consecutive numbered strings")
            label = text(option["label"], "option label")
            require(label.casefold().strip() not in labels, "duplicate option labels")
            labels.add(label.casefold().strip())
            text(option["tradeoff"], "option tradeoff")
    require(status not in {"active", "paused"} or pending is not None, "active/paused state must retain the offered choice")
    require(status != "completed" or pending is None, "completed state cannot still offer a decision")

    ending = state["ending"]
    if status == "completed":
        require(decisions > 0, "a completed scenario requires an actual player decision; use stopped for immediate exits")
        obj(ending, {"title", "summary", "pixel_art", "sparkle", "rationale_decisions"}, "ending")
        require(3 <= len(text(ending["title"], "ending title").split()) <= 7, "ending title needs 3-7 words")
        strings(ending["summary"], "ending summary")
        strings(ending["pixel_art"], "ending pixel_art")
        require(2 <= len(ending["summary"]) <= 4 and 2 <= len(ending["pixel_art"]) <= 3, "ending needs 2-4 summary and 2-3 pixel-art sentences")
        require(integer(ending["sparkle"], "sparkle", 1) <= 3, "sparkle must be 1-3")
        rationale = array(ending["rationale_decisions"], "rationale_decisions")
        for number in rationale:
            require(integer(number, "rationale decision", 1) <= decisions, "Sparkle cites an unmade decision")
        require(bool(rationale) and len(set(rationale)) == len(rationale), "Sparkle needs distinct actual decision references")
    else:
        require(ending is None, "unfinished/stopped state cannot claim a mandatory completed ending")

    minimum, maximum = DEPTHS[depth]
    warnings = []
    if status == "completed" and (decisions < minimum or maximum is not None and decisions > maximum):
        warnings.append("Completed outside the target depth range; verify a natural resolution, not padding or a forced cutoff.")
    return {"valid": True, "schema_version": "3.0", "continuity_complete": True,
            "resume_ready": status != "completed" and pending is not None,
            "minimum_decisions": minimum, "maximum_decisions": maximum, "pending_consequences": pending_count,
            "warnings": warnings, "scope": "structure_only; no consent, source-truth, narrative-quality, or Sparkle-merit verification"}


def validate_transition(previous, current):
    validate_current(previous)
    validate_current(current)
    require(previous["scenario_id"] == current["scenario_id"], "transition checks require the same scenario; validate new campaign scenarios separately")
    delta = current["decision_count"] - previous["decision_count"]
    require(delta in (0, 1), "one transition cannot skip or undo player decisions")
    require(current["decision_history"][:previous["decision_count"]] == previous["decision_history"], "past decisions cannot be silently rewritten")
    if delta == 0:
        mutable = {"status", "tone", "depth", "lite", "experience", "audience", "focus", "pending_choice", "current_beat"}
        require(all(current[key] == previous[key] for key in ROOT_KEYS - mutable), "pause/resume/settings changes cannot advance or rewrite the story")
        if current["pending_choice"] != previous["pending_choice"] or current["current_beat"] != previous["current_beat"]:
            stopping = previous["status"] in {"active", "paused"} and current["status"] == "stopped" and current["pending_choice"] is None
            if not stopping:
                require(previous["status"] == current["status"] == "active" and current["pending_choice"] is not None,
                        "choice reframing requires active play and a new offered choice")
                require(current["pending_choice"]["beat_id"] != previous["pending_choice"]["beat_id"], "reframed options need a new beat ID to avoid stale selections")
        require(current["status"] != "completed" or previous["status"] == "completed", "completion must follow an actual decision")
    else:
        require(previous["status"] == "active", "resume paused/stopped state explicitly before applying a choice")
        choice = previous["pending_choice"]
        event = current["decision_history"][-1]
        option = next((o for o in choice["options"] if o["id"] == event["choice_id"]), None)
        require(option is not None and event["beat_id"] == choice["beat_id"] and event["choice_text"] == option["label"], "new history must match the actually offered choice")
        old_facts = {fact["id"]: fact for fact in previous["facts"]}
        new_facts = {fact["id"]: fact for fact in current["facts"]}
        require(all(new_facts.get(key) == value for key, value in old_facts.items()), "retain established facts; append dated updates instead of retconning")
        for key in ("mode", "campaign_phase", "campaign_history", "grounding"):
            require(current[key] == previous[key], f"decision transition cannot silently change {key}")
        new_scars = {scar["id"]: scar for scar in current["scars"]}
        for scar in previous["scars"]:
            updated = new_scars.get(scar["id"])
            require(updated is not None and all(updated[key] == scar[key] for key in ("description", "cause")), "scars cannot disappear or lose their cause")
            require(updated["repairs"][:len(scar["repairs"])] == scar["repairs"], "retain earlier repair evidence")
        require({p["id"] for p in previous["stakeholders"]} <= {p["id"] for p in current["stakeholders"]}, "retain stakeholder continuity; describe departures in their state")
        actual_changes = {}
        for key in ("capabilities", "constraints"):
            if previous[key] != current[key]:
                actual_changes[(key, current["scenario_id"])] = (previous[key], current[key])
        names_before = {person["id"]: person["name"] for person in previous["stakeholders"]}
        names_after = {person["id"]: person["name"] for person in current["stakeholders"]}
        for sid, name in names_before.items():
            if names_after[sid] != name:
                actual_changes[("stakeholder_name", sid)] = (name, names_after[sid])
        logged_changes = {(change["kind"], change["subject_id"]): (change["before"], change["after"]) for change in event["context_changes"]}
        require(logged_changes == actual_changes, "capability/constraint/identity changes need exact before/after context records")
        for old in previous["deferred_consequences"]:
            new = next((d for d in current["deferred_consequences"] if d["id"] == old["id"]), None)
            require(new is not None, "do not drop deferred consequences; resolve or cancel with a reason")
            require(all(new[key] == old[key] for key in ("summary", "cause", "trigger_decision")), "do not silently rewrite causal history")
            require(old["status"] == "pending" or new == old, "settled consequences cannot silently reopen")
    return {"valid": True, "decision_delta": delta, "scope": "structural transition only; verify user intent and narrative causality separately"}
