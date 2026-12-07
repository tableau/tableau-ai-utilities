#!/usr/bin/env python3
"""Validate and score normalized Tableau Pulse audit findings."""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

VERSION = "1.0"
STATUSES = {"assessed", "partial", "failed"}
SEVERITIES = ("low", "medium", "high", "critical")
PENALTIES = {"low": 0.5, "medium": 2, "high": 5, "critical": 10}
TOP_KEYS = {"methodology_version", "definitions", "findings"}
REQUIRED_FINDING = {"definition_id", "rule_id", "evidence_key", "severity", "summary"}


class InputError(ValueError):
    """Raised when an audit document violates the contract."""


def require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{label} must be a non-empty string")
    return value.strip()


def grade(score: float) -> str:
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100:
        raise InputError("score must be finite and between 0 and 100")
    bands = ((97, "A+"), (93, "A"), (90, "A-"), (87, "B+"), (83, "B"),
             (80, "B-"), (77, "C+"), (73, "C"), (70, "C-"), (67, "D+"),
             (63, "D"), (60, "D-"))
    return next((label for threshold, label in bands if score >= threshold), "F")


def parse(payload: Any) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    if not isinstance(payload, dict):
        raise InputError("input must be a JSON object")
    extra = set(payload) - TOP_KEYS
    if extra:
        raise InputError(f"unknown top-level keys: {sorted(extra)}")
    if payload.get("methodology_version") != VERSION:
        raise InputError(f"methodology_version must be {VERSION}")
    definitions_raw, findings_raw = payload.get("definitions"), payload.get("findings")
    if not isinstance(definitions_raw, list) or not isinstance(findings_raw, list):
        raise InputError("definitions and findings must be arrays")

    definitions, ids = [], set()
    for index, item in enumerate(definitions_raw):
        if not isinstance(item, dict):
            raise InputError(f"definitions[{index}] must be an object")
        extra_definition = set(item) - {"id", "name", "status"}
        if extra_definition:
            raise InputError(f"definitions[{index}] has unknown keys: {sorted(extra_definition)}")
        definition_id = require_text(item.get("id"), f"definitions[{index}].id")
        if definition_id in ids:
            raise InputError(f"duplicate definition id: {definition_id}")
        status = item.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            raise InputError(f"definitions[{index}].status must be one of {sorted(STATUSES)}")
        ids.add(definition_id)
        definitions.append({"id": definition_id, "name": require_text(item.get("name"), f"definitions[{index}].name"), "status": status})

    status_by_id = {item["id"]: item["status"] for item in definitions}
    findings = []
    for index, item in enumerate(findings_raw):
        if not isinstance(item, dict):
            raise InputError(f"findings[{index}] must be an object")
        missing = REQUIRED_FINDING - set(item)
        extra_finding = set(item) - REQUIRED_FINDING - {"observation"}
        if missing:
            raise InputError(f"findings[{index}] missing keys: {sorted(missing)}")
        if extra_finding:
            raise InputError(f"findings[{index}] has unknown keys: {sorted(extra_finding)}")
        definition_id = require_text(item["definition_id"], f"findings[{index}].definition_id")
        if definition_id not in status_by_id:
            raise InputError(f"findings[{index}] references unknown definition: {definition_id}")
        if status_by_id[definition_id] == "failed":
            raise InputError(f"findings[{index}] cannot reference a failed definition")
        severity = require_text(item["severity"], f"findings[{index}].severity").lower()
        if severity not in SEVERITIES:
            raise InputError(f"findings[{index}].severity must be one of {list(SEVERITIES)}")
        observation = item.get("observation", False)
        if not isinstance(observation, bool):
            raise InputError(f"findings[{index}].observation must be boolean")
        findings.append({
            "definition_id": definition_id,
            "rule_id": require_text(item["rule_id"], f"findings[{index}].rule_id"),
            "evidence_key": require_text(item["evidence_key"], f"findings[{index}].evidence_key"),
            "severity": severity,
            "summary": require_text(item["summary"], f"findings[{index}].summary"),
            "observation": observation,
        })
    return definitions, findings


def _score_legacy(payload: Any) -> dict[str, Any]:
    definitions, findings = parse(payload)
    observations = [item for item in findings if item["observation"]]
    deduped: dict[tuple[str, str, str], dict[str, Any]] = {}
    for item in (item for item in findings if not item["observation"]):
        key = (item["definition_id"], item["rule_id"], item["evidence_key"])
        current = deduped.get(key)
        if current is None or (SEVERITIES.index(item["severity"]), item["summary"]) > (SEVERITIES.index(current["severity"]), current["summary"]):
            deduped[key] = item
    scored_findings = [deduped[key] for key in sorted(deduped)]
    observations.sort(key=lambda item: (item["definition_id"],item["rule_id"],item["evidence_key"],item["summary"]))

    results, composite_values = [], []
    for definition in sorted(definitions, key=lambda d:d["id"]):
        if definition["status"] == "failed":
            results.append({**definition, "score": None, "grade": None, "provisional": False, "finding_count": 0, "readiness": "not_assessed"})
            continue
        own = [item for item in scored_findings if item["definition_id"] == definition["id"]]
        value = max(0.0, 100.0 - sum(PENALTIES[item["severity"]] for item in own))
        provisional = definition["status"] == "partial"
        if not provisional:
            composite_values.append(value)
        readiness = "not_ready" if any(item['severity'] == 'critical' for item in own) else (
            "not_assessed" if provisional else "no_critical_findings")
        results.append({**definition, "score": value, "grade": grade(value), "provisional": provisional, "finding_count": len(own), "readiness": readiness})

    overall = float(round(sum(Fraction(v) for v in composite_values) / len(composite_values), 2)) if composite_values else None
    return {
        "methodology_version": VERSION,
        "coverage": {status: sum(item["status"] == status for item in definitions) for status in sorted(STATUSES)},
        "overall_score": overall,
        "overall_grade": grade(overall) if overall is not None else None,
        "overall_readiness": "not_ready" if any(item["readiness"] == "not_ready" for item in results) else (
            "not_assessed" if not results or any(item["readiness"] == "not_assessed" for item in results) else "no_critical_findings"),
        "definitions": results,
        "findings": scored_findings,
        "observations": observations,
    }


def score(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise InputError("input must be a JSON object")
    try:
        json.dumps(payload, allow_nan=False)
    except (ValueError, TypeError, RecursionError) as exc:
        raise InputError("input must contain finite JSON values") from exc
    if payload.get("methodology_version") == "2.0":
        from audit_contract import validate
        result = _score_legacy(validate(payload))
        result["methodology_version"] = "2.0"
        original = {d["id"]:d for d in payload["definitions"]}
        for definition in result["definitions"]:
            source = original[definition["id"]]
            definition["name"] = source["name"]
            definition["checked_rules"] = len(source["checks"])
            if source["status"] == "partial":
                definition["score"] = definition["grade"] = None
            if source.get("reason"):
                definition["reason"] = source["reason"]
        result["audit_metadata"] = payload["audit_metadata"]
        result["inventory_coverage"] = payload["coverage"]
        if not payload["coverage"]["inventory_complete"] and result["overall_readiness"] != "not_ready":
            result["overall_readiness"] = "not_assessed"
        result["warnings"] = []
        if not payload["coverage"]["inventory_complete"] or any(d["status"] != "assessed" for d in payload["definitions"]):
            result["warnings"].append("Partial coverage: the composite describes only fully assessed definitions; do not generalize it to the whole scope.")
        result["evidence_scope"] = "Structure and arithmetic validated; source truth, rule selection and numeric metric correctness not verified."
        result["findings"] = sorted([f for f in payload["findings"] if not f.get("observation",False)], key=lambda f:(f["definition_id"],f["rule_id"],f["evidence_key"]))
        result["observations"] = sorted([f for f in payload["findings"] if f.get("observation",False)], key=lambda f:(f["definition_id"],f["rule_id"],f["evidence_key"]))
        result["assessment_ledger"] = payload["definitions"]
    else:
        result = _score_legacy(payload)
        result["warnings"] = ["Legacy arithmetic-only input: assessment evidence and inventory completeness were not validated. Reassess as methodology 2.0 for delivery."]
    result["included_definitions"] = result["coverage"]["assessed"]
    result["total_definitions"] = sum(result["coverage"].values())
    if not result["total_definitions"]:
        result["warnings"].append("Empty inventory: no score or readiness assurance is available.")
    return result

def strict_json(value):
    def pairs(items):
        result = {}
        for key, item in items:
            if key in result:
                raise InputError(f"duplicate JSON key: {key}")
            result[key] = item
        return result
    def constant(value):
        raise InputError(f"non-finite JSON value: {value}")
    return json.loads(value, object_pairs_hook=pairs, parse_constant=constant)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="normalized Pulse audit JSON")
    parser.add_argument("--pretty", action="store_true", help="indent JSON output")
    parser.add_argument("--require-current", action="store_true", help="require methodology 2.0 evidence ledger")
    args = parser.parse_args()
    try:
        result = score(strict_json(args.input.read_text(encoding="utf-8-sig")))
        if args.require_current and result["methodology_version"] != "2.0":
            raise InputError("methodology 2.0 is required")
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error":str(exc)}), file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, indent=2 if args.pretty else None, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
