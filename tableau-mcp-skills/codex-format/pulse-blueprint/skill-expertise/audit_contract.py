"""Schema-2 evidence ledger validation; does not authenticate evidence or call Tableau."""
from datetime import datetime, timezone
import json

METHOD = "2.0"
STATUSES = {"assessed", "partial", "failed"}
CHECK_STATUSES = {"pass", "fail", "not_assessed", "not_applicable"}
SEVERITIES = {"low", "medium", "high", "critical"}

def require(value, message):
    if not value:
        raise ValueError(message)

def text(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label} must be a nonempty string")
    return value.strip()

def enum(value, choices, label):
    result = text(value, label)
    require(result == value and result in choices, f"invalid {label}: {result}")
    return result

def identifier(value, label):
    result = text(value, label)
    require(result == value, f"{label} must not contain surrounding whitespace")
    return result

def keys(value, allowed, label):
    require(isinstance(value, dict), f"{label} must be an object")
    require(all(isinstance(k, str) for k in value), f"{label} keys must be strings")
    require(not set(value) - allowed, f"{label} has unknown keys: {sorted(set(value)-allowed)}")

def instant(value, label):
    text(value, label)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        require(parsed.tzinfo is not None, f"{label} requires a timezone")
        return parsed.astimezone(timezone.utc)
    except OverflowError as exc:
        raise ValueError(f"{label} is outside the supported UTC range") from exc

def evidence(value, as_of):
    keys(value, {"source", "property", "observed_value", "observed_at", "presence", "complete_object"}, "evidence")
    text(value.get("source"), "evidence.source")
    text(value.get("property"), "evidence.property")
    require("observed_value" in value, "evidence.observed_value required, including explicit null")
    require(instant(value.get("observed_at"), "evidence.observed_at") <= as_of, "evidence is later than audit observation")
    presence = enum(value.get("presence"), {"returned", "complete_object_absence"}, "evidence.presence")
    if "complete_object" in value:
        require(type(value["complete_object"]) is bool, "complete_object must be boolean")
    if presence == "complete_object_absence":
        require(value.get("complete_object") is True and value["observed_value"] is None,
                "absence requires an explicit complete-object assertion and null value")

def pair(value):
    keys(value, {"rule_id", "evidence_key"}, "required check")
    return identifier(value.get("rule_id"), "rule_id"), identifier(value.get("evidence_key"), "evidence_key")

def validate(payload):
    """Return legacy arithmetic input after validating a single-site schema-2 ledger."""
    keys(payload, {"methodology_version", "audit_metadata", "coverage", "definitions", "findings"}, "audit")
    require(payload.get("methodology_version") == METHOD, "methodology_version must be 2.0")
    try:
        json.dumps(payload, allow_nan=False)
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("input must contain finite JSON values") from exc
    meta = payload.get("audit_metadata")
    keys(meta, {"server_id", "site_id", "scope", "observed_at", "policy_id", "visibility", "rule_selection"}, "audit_metadata")
    for key in ("server_id", "site_id", "scope", "policy_id", "visibility", "rule_selection"):
        text(meta.get(key), "audit_metadata."+key)
    as_of = instant(meta.get("observed_at"), "audit_metadata.observed_at")
    coverage = payload.get("coverage")
    keys(coverage, {"inventory_complete", "limitations"}, "coverage")
    require(type(coverage.get("inventory_complete")) is bool, "inventory_complete must be boolean")
    limitations = coverage.get("limitations")
    require(isinstance(limitations, list) and all(isinstance(x, str) and x.strip() for x in limitations), "limitations must be a string array")
    if not coverage["inventory_complete"]:
        require(bool(limitations), "incomplete inventory requires limitations")
    definitions, findings = payload.get("definitions"), payload.get("findings")
    require(isinstance(definitions, list) and isinstance(findings, list), "definitions and findings must be arrays")
    projected, by_id, failures = [], {}, set()
    for definition in definitions:
        keys(definition, {"id", "name", "status", "reason", "required_checks", "checks"}, "definition")
        did = text(definition.get("id"), "definition.id")
        require(did == definition["id"], "definition ID must not contain surrounding whitespace")
        require(did not in by_id, "duplicate definition id")
        require(isinstance(definition.get("name"), str), "definition.name must be an observed string; empty is allowed")
        status = enum(definition.get("status"), STATUSES, "definition.status")
        if status != "assessed":
            text(definition.get("reason"), "definition.reason")
        required = definition.get("required_checks")
        checks = definition.get("checks")
        require(isinstance(required, list) and isinstance(checks, list), "required_checks and checks must be arrays")
        required_pairs = [pair(item) for item in required]
        require(len(required_pairs) == len(set(required_pairs)), "duplicate required check")
        seen, applicable = set(), 0
        if status == "failed":
            require(not checks, "failed definition cannot have checks; use partial when some evidence exists")
        for check in checks:
            keys(check, {"rule_id", "evidence_key", "status", "reason", "evidence"}, "check")
            key = identifier(check.get("rule_id"), "check.rule_id"), identifier(check.get("evidence_key"), "check.evidence_key")
            require(key not in seen, "duplicate check")
            seen.add(key)
            cstatus = enum(check.get("status"), CHECK_STATUSES, "check.status")
            if cstatus in {"pass", "fail"}:
                applicable += 1
                evidence(check.get("evidence"), as_of)
            else:
                text(check.get("reason"), "check.reason")
            if status == "assessed":
                require(cstatus != "not_assessed", "assessed definition has an unassessed check")
            if cstatus == "fail":
                failures.add((did, *key))
        if status != "failed":
            require(seen == set(required_pairs), "checks must exactly match selected required_checks")
        if status == "assessed":
            require(applicable > 0, "assessed definition requires applicable checked evidence")
        by_id[did] = definition
        projected.append({"id":did,"name":definition["name"] if definition["name"].strip() else "(unnamed)","status":status})
    normalized, seen, observations = [], set(), set()
    for finding in findings:
        keys(finding, {"definition_id", "rule_id", "evidence_key", "severity", "summary", "observation", "evidence", "rationale"}, "finding")
        did = identifier(finding.get("definition_id"), "finding.definition_id")
        require(did in by_id and by_id[did]["status"] != "failed", "finding references unknown or failed definition")
        rule = identifier(finding.get("rule_id"), "finding.rule_id")
        field = identifier(finding.get("evidence_key"), "finding.evidence_key")
        severity = enum(finding.get("severity"), SEVERITIES, "finding.severity")
        summary = text(finding.get("summary"), "finding.summary")
        observation = finding.get("observation", False)
        require(type(observation) is bool, "observation must be boolean")
        key = (did, rule, field)
        if observation:
            require(key not in observations and key not in failures, "duplicate or contradictory observation")
            observations.add(key)
            evidence(finding.get("evidence"), as_of)
        else:
            require(key in failures, "scored finding requires a matching failed check")
            require(key not in seen, "duplicate scored finding; reconcile evidence first")
            require("evidence" not in finding, "scored evidence belongs on the matching check")
            text(finding.get("rationale"), "scored finding rationale")
            seen.add(key)
        normalized.append({"definition_id":did,"rule_id":rule,"evidence_key":field,"severity":severity,"summary":summary,"observation":observation})
    require(seen == failures, "every failed check requires a scored finding")
    return {"methodology_version":"1.0","definitions":projected,"findings":normalized}
