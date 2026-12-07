#!/usr/bin/env python3
"""Validate governance scan structure and compute scores; never verify source truth."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
import json
from pathlib import Path
import sys

DOMAINS = {"modification_age", "adoption", "trust_lineage", "naming", "structure", "performance", "metadata"}
SEVERITY_SCORE = {"LOW": 90, "MEDIUM": 75, "HIGH": 50, "CRITICAL": 0}
STATUSES = {"assessed", "partial", "failed"}
BANDS = [(97,"A+"),(93,"A"),(90,"A-"),(87,"B+"),(83,"B"),(80,"B-"),
         (77,"C+"),(73,"C"),(70,"C-"),(67,"D+"),(63,"D"),(60,"D-"),(0,"F")]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def string(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"{label} must be a nonempty string")
    return value

def enum(value, choices, label):
    string(value, label)
    require(value in choices, f"invalid {label}: {value}")
    return value

def timestamp(value, label):
    string(value, label)
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"{label} must be an ISO timestamp") from None
    require(result.tzinfo is not None, f"{label} requires a timezone")
    return result

def grade(score):
    require(not isinstance(score, bool) and isinstance(score, (int, float, Fraction))
            and 0 <= score <= 100, "score must be finite and between 0 and 100")
    return next(label for minimum, label in BANDS if score >= minimum)

def displayed(value):
    # Exact fractions avoid intermediate rounding; ties round to even.
    return float(round(value, 2))

def evidence(value, end):
    require(isinstance(value, dict), "check evidence must be an object")
    for key in ("property", "source"):
        string(value.get(key), f"evidence.{key}")
    require("observed_value" in value, "evidence.observed_value is required (null is explicit)")
    require(timestamp(value.get("observed_at"), "evidence.observed_at") <= end,
            "evidence observation is after scan observation")

def score_scan(payload):
    require(isinstance(payload, dict), "scan must be an object")
    try:
        json.dumps(payload, allow_nan=False)
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("scan must contain finite JSON values") from exc
    version = payload.get("schema_version", 1)
    require(type(version) is int and version in (1, 2), "unsupported schema_version")
    current = version == 2
    warnings = []
    if current:
        meta = payload.get("scan_metadata")
        require(isinstance(meta, dict), "scan_metadata must be an object")
        for key in ("server_id", "site_id", "policy", "methodology_version", "visibility_note"):
            string(meta.get(key), f"scan_metadata.{key}")
        require(isinstance(meta.get("scope"), dict) and bool(meta["scope"]), "scope required")
        require(isinstance(meta.get("effective_policy"), dict) and bool(meta["effective_policy"]), "effective_policy required")
        end = timestamp(meta.get("observed_at"), "scan_metadata.observed_at")
        coverage = payload.get("coverage")
        require(isinstance(coverage, dict), "coverage must be an object")
        complete = coverage.get("inventory_complete_for_visible_scope")
        require(type(complete) is bool, "inventory completeness must be boolean")
        limitations = coverage.get("limitations")
        require(isinstance(limitations, list) and all(isinstance(x, str) and x.strip() for x in limitations),
                "coverage limitations must be a string array")
        if not complete:
            require(bool(limitations), "incomplete inventory requires a limitation")
            warnings.append("Inventory incomplete: scores describe only the assessed subset.")
    else:
        warnings.append("Legacy arithmetic-only input: assessment evidence and typed identity are not validated. Recollect as schema 2 before reporting a governance grade.")
    entities, findings = payload.get("entities"), payload.get("findings")
    require(isinstance(entities, list), "entities must be an array")
    require(isinstance(findings, list), "findings must be an array")
    by_key, status_counts, expected_failures = {}, Counter(), set()
    for index, entity in enumerate(entities):
        require(isinstance(entity, dict), f"entities[{index}] must be an object")
        eid = string(entity.get("id"), "entity.id")
        kind = string(entity.get("type"), "entity.type") if current else "legacy"
        key = (kind, eid)
        require(key not in by_key, f"duplicate entity: {key}")
        status = enum(entity.get("status"), STATUSES, "status")
        applicable = entity.get("applicable_domains")
        require(isinstance(applicable, list), "applicable_domains must be an array")
        require(all(isinstance(x, str) and x in DOMAINS for x in applicable), "unknown domain")
        require(len(applicable) == len(set(applicable)), "duplicate applicable domain")
        include = entity.get("include_in_score")
        require(type(include) is bool, "include_in_score must be boolean")
        if include:
            require(status == "assessed", "only assessed entities may be included")
            require(bool(applicable), "scored entities require applicable domains")
        if current:
            string(entity.get("name"), "entity.name")
            if not include:
                string(entity.get("exclusion_reason"), "exclusion_reason")
            assessments = entity.get("assessments")
            require(isinstance(assessments, dict) and set(assessments) == set(applicable),
                    "assessments must match applicable_domains")
            for domain, assessment in assessments.items():
                require(isinstance(assessment, dict), "domain assessment must be an object")
                astatus = enum(assessment.get("status"), {"assessed", "partial", "not_assessed"}, "assessment status")
                if status == "assessed":
                    require(astatus == "assessed", "assessed entity has incomplete domain")
                checks = assessment.get("checks")
                require(isinstance(checks, list), "checks must be an array")
                if astatus == "assessed":
                    require(bool(checks), "assessed domain requires checks")
                else:
                    string(assessment.get("reason"), "incomplete domain reason")
                rules = set()
                for check in checks:
                    require(isinstance(check, dict), "check must be an object")
                    rule = string(check.get("rule_id"), "check.rule_id")
                    require(rule not in rules, "duplicate check rule")
                    rules.add(rule)
                    state = enum(check.get("status"), {"pass", "fail", "not_assessed", "not_applicable"}, "check status")
                    if state in {"pass", "fail"}:
                        evidence(check.get("evidence"), end)
                    else:
                        string(check.get("reason"), "check reason")
                    if astatus == "assessed":
                        require(state != "not_assessed", "assessed domain has an unassessed check")
                    if state == "fail":
                        expected_failures.add((key, domain, rule))
                if astatus == "assessed":
                    require(any(c["status"] in {"pass", "fail"} for c in checks),
                            "assessed domain requires at least one applicable check")
        by_key[key] = entity
        status_counts[status] += 1
    worst, seen, severity_counts = {}, set(), Counter()
    for finding in findings:
        require(isinstance(finding, dict), "finding must be an object")
        eid = string(finding.get("entity_id"), "finding.entity_id")
        kind = string(finding.get("entity_type"), "finding.entity_type") if current else "legacy"
        key = (kind, eid)
        require(key in by_key, f"finding references unknown entity: {key}")
        domain = enum(finding.get("domain"), DOMAINS, "finding domain")
        require(domain in by_key[key]["applicable_domains"], "finding domain not applicable")
        rule = string(finding.get("rule_id"), "finding.rule_id")
        severity = enum(finding.get("severity"), SEVERITY_SCORE, "severity")
        fkey = (key, domain, rule)
        require(fkey not in seen, f"duplicate finding: {fkey}")
        if current:
            require(fkey in expected_failures, "finding requires a matching failed check with evidence")
            for field in ("summary", "recommendation"):
                string(finding.get(field), f"finding.{field}")
        seen.add(fkey)
        severity_counts[severity] += 1
        pair = (key, domain)
        worst[pair] = min(worst.get(pair, 100), SEVERITY_SCORE[severity])
    if current:
        require(seen == expected_failures, "failed checks require matching findings")
    entity_results, domain_values, exact_scores = [], defaultdict(list), []
    for key, entity in sorted(by_key.items()):
        if not entity["include_in_score"]:
            continue
        values = []
        for domain in sorted(entity["applicable_domains"]):
            value = worst.get((key, domain), 100)
            values.append(value)
            domain_values[domain].append(value)
        exact = Fraction(sum(values), len(values))
        exact_scores.append(exact)
        score = displayed(exact)
        entity_results.append({"type": key[0], "id": key[1], "score": score, "grade": grade(score)})
    overall = displayed(sum(exact_scores) / len(exact_scores)) if exact_scores else None
    domain_scores = {}
    for domain, values in sorted(domain_values.items()):
        score = displayed(Fraction(sum(values), len(values)))
        domain_scores[domain] = {"score": score, "grade": grade(score), "assessed_entities": len(values)}
    included = len(exact_scores)
    if included < len(entities):
        warnings.append("Excluded entities may differ systematically; do not generalize this subset score to the whole scope.")
    if not included:
        warnings.append("No scored entities: no governance score or grade is available.")
    return {"schema_version": version, "score": overall, "grade": grade(overall) if overall is not None else None,
            "validation_scope": "structure and arithmetic only; source truth and rule selection require review",
            "included_entities": included, "total_entities": len(entities), "excluded_entities": len(entities)-included,
            "coverage": dict(sorted(status_counts.items())), "warnings": warnings,
            "severity_counts": {s: severity_counts[s] for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW")},
            "domain_scores": domain_scores, "entity_scores": entity_results}

def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"duplicate JSON key: {key}")
            result[key] = value
        return result
    def constant(value):
        raise ValueError(f"non-finite JSON value: {value}")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--pretty", action="store_true")
    parser.add_argument("--require-current", action="store_true", help="Reject legacy arithmetic-only scans")
    args = parser.parse_args()
    try:
        payload = strict_json(args.input.read_text(encoding="utf-8-sig"))
        result = score_scan(payload)
        require(not args.require_current or result["schema_version"] == 2, "schema 2 is required")
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2 if args.pretty else None, sort_keys=True, allow_nan=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

