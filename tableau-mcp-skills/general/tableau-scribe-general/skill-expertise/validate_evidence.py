#!/usr/bin/env python3
"""Validate and normalize a Tableau Scribe evidence ledger."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any

ARTIFACT_TYPES = {"dashboard_documentation", "datasource_dictionary"}
TARGET_KINDS = {"view", "workbook", "datasource"}
SOURCE_TYPES = {"user_provided", "view_image", "view_metadata", "workbook_metadata", "datasource_metadata", "lineage", "queried_data"}
STATUSES = {"observed", "inferred", "unknown", "conflicted"}
TOP_KEYS = {"artifact_type", "query_authorized", "target", "sources", "records"}
OPTIONAL_TOP_KEYS = {"schema_version", "coverage", "query_authorizations", "summary"}
TARGET_KEYS = {"id", "name", "kind"}
SOURCE_KEYS = {"id", "type", "scope"}
RECORD_KEYS = {"id", "subject", "attribute", "value", "status", "sources", "note"}
SOURCE_EXTRA_KEYS = {"locator", "retrieved_at", "target", "revision", "query", "authorization_id"}


class InputError(ValueError):
    """Raised when a ledger violates the evidence contract."""


def require_text(value: Any, label: str, maximum: int = 500) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{label} must be a non-empty string")
    value = value.strip()
    if len(value) > maximum:
        raise InputError(f"{label} exceeds {maximum} characters")
    return value


def require_keys(item: Any, required: set[str], allowed: set[str], label: str) -> None:
    if not isinstance(item, dict):
        raise InputError(f"{label} must be an object")
    if any(not isinstance(key, str) for key in item):
        raise InputError(f"{label} keys must be strings")
    missing, extra = required - set(item), set(item) - allowed
    if missing:
        raise InputError(f"{label} missing keys: {sorted(missing)}")
    if extra:
        raise InputError(f"{label} has unknown keys: {sorted(extra)}")


def valid_value(value: Any) -> bool:
    def valid_scalar(item: Any) -> bool:
        if isinstance(item, float):
            return math.isfinite(item)
        return isinstance(item, (str, int, bool))
    scalar = value is None or valid_scalar(value)
    sequence = isinstance(value, list) and len(value) <= 20 and all(item is not None and valid_scalar(item) for item in value)
    return scalar or sequence


def require_enum(value: Any, allowed: set[str], label: str) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise InputError(f"{label} must be one of {sorted(allowed)}")
    return value


# Ledger version 2 checks: provenance, scoped query evidence and coverage.
# Formerly ledger_v2.py; merged so the validator is a single self-contained file.

def text(value: Any, label: str, nullable: bool = False) -> str | None:
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise ValueError(f"{label} must be non-empty text of at most 4096 characters")
    return value.strip()


def keys(value: Any, required: set[str], allowed: set[str], label: str) -> None:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise ValueError(f"{label} must be an object with string keys")
    if required - set(value) or set(value) - allowed:
        raise ValueError(f"{label} missing/unknown keys: {sorted(required-set(value))} / {sorted(set(value)-allowed)}")


def integer(value: Any, label: str, nullable: bool = False) -> int | None:
    if nullable and value is None:
        return None
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"{label} must be a non-negative integer")
    return value


def strings(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array")
    result = [text(item, label) for item in value]
    if len(set(result)) != len(result):
        raise ValueError(f"{label} must not contain duplicates")
    return result


def identity(value: Any, label: str, resolved: bool = False) -> dict[str, Any]:
    expected = {"id", "kind", "site_id", "server"}
    keys(value, expected, expected, label)
    result = {key: text(value[key], f"{label}.{key}", nullable=not resolved) for key in expected}
    if result["kind"] not in ("view", "workbook", "datasource"):
        raise ValueError(f"{label}.kind must identify a view, workbook, or datasource")
    return result


def timestamp(value: Any, label: str) -> str:
    value = text(value, label)
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("missing timezone")
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO datetime with timezone") from exc
    return value


def validate_extended(payload, version, target, sources, records):
    v2 = version == "2.0"
    if v2:
        keys(payload, {"coverage", "query_authorizations"}, set(payload), "version 2 input")
        if not {"site_id", "server"} <= set(target):
            raise ValueError("version 2 target requires site_id and server (null when unresolved)")
    if "summary" in payload and not isinstance(payload["summary"], dict):
        raise ValueError("summary must be an object; derived values are always recomputed")

    authorizations = payload.get("query_authorizations", [])
    if not isinstance(authorizations, list):
        raise ValueError("query_authorizations must be an array")
    approved = {}
    normalized_authorizations = []
    for auth in authorizations:
        expected = {"id", "target", "fields", "filters", "purpose", "approval_ref", "row_limit"}
        keys(auth, expected, expected, "query authorization")
        item = {"id": text(auth["id"], "authorization.id"), "target": identity(auth["target"], "authorization.target", True),
                "fields": strings(auth["fields"], "authorization.fields"), "filters": strings(auth["filters"], "authorization.filters"), "purpose": text(auth["purpose"], "authorization.purpose"),
                "approval_ref": text(auth["approval_ref"], "authorization.approval_ref"), "row_limit": integer(auth["row_limit"], "authorization.row_limit")}
        if not item["fields"] or item["row_limit"] == 0:
            raise ValueError("query authorization requires explicit fields and a positive row limit")
        if item["id"] in approved:
            raise ValueError("duplicate query authorization ID")
        approved[item["id"]] = item
        normalized_authorizations.append(item)
    if approved and not payload["query_authorized"]:
        raise ValueError("query authorizations conflict with query_authorized=false")

    provenance_gaps = []
    for source in sources:
        label = f"source {source['id']}"
        required = {"locator", "retrieved_at", "target"}
        if v2 and not required <= set(source):
            raise ValueError(f"{label} requires locator, retrieved_at, and target")
        for key in ("locator", "revision"):
            if key in source:
                source[key] = text(source[key], f"{label}.{key}", nullable=key == "revision")
        if "retrieved_at" in source:
            source["retrieved_at"] = timestamp(source["retrieved_at"], label + ".retrieved_at")
        if "target" in source:
            source["target"] = identity(source["target"], label + ".target")
            if any(source["target"][key] is None for key in ("id", "site_id", "server")):
                provenance_gaps.append(source["id"])
        else:
            provenance_gaps.append(source["id"])
        if source["type"] != "queried_data" and ({"query", "authorization_id"} & set(source)):
            raise ValueError(f"{label}: query context belongs only to queried_data")
        if source["type"] == "queried_data" and (v2 or "query" in source or "authorization_id" in source):
            auth_id = text(source.get("authorization_id"), label + ".authorization_id")
            if auth_id not in approved:
                raise ValueError(f"{label} has no matching scoped query authorization")
            auth = approved[auth_id]
            if source.get("target") != auth["target"]:
                raise ValueError(f"{label} target differs from its query authorization")
            query = source.get("query")
            expected = {"fields", "filters", "grain", "row_limit", "returned_rows", "aggregation"}
            keys(query, expected, expected, label + ".query")
            query = {"fields": strings(query["fields"], label + ".fields"), "filters": strings(query["filters"], label + ".filters"),
                     "grain": text(query["grain"], label + ".grain"), "aggregation": text(query["aggregation"], label + ".aggregation"),
                     "row_limit": integer(query["row_limit"], label + ".row_limit"), "returned_rows": integer(query["returned_rows"], label + ".returned_rows")}
            if not query["fields"] or not set(query["fields"]) <= set(auth["fields"]):
                raise ValueError(f"{label} fields exceed authorized query scope")
            if set(query["filters"]) != set(auth["filters"]):
                raise ValueError(f"{label} filters differ from authorized query scope")
            if not 0 < query["row_limit"] <= auth["row_limit"] or query["returned_rows"] > query["row_limit"]:
                raise ValueError(f"{label} query row limits are inconsistent or exceed authorization")
            source["query"] = query
            source["authorization_id"] = auth_id

    extension = {"query_authorizations": normalized_authorizations} if v2 or "query_authorizations" in payload else {}
    counts = {"expected": None, "inventoried": 0, "documented": 0, "excluded": 0, "unresolved": 0}
    local_subject_ids = []
    completion = "legacy_unassessed"
    receipt = None
    if "coverage" in payload:
        coverage = payload["coverage"]
        expected = {"inventory_complete", "expected_count", "items"}
        keys(coverage, expected, expected | ({"receipt"} if v2 else set()), "coverage")
        if not isinstance(coverage["inventory_complete"], bool) or not isinstance(coverage["items"], list):
            raise ValueError("coverage requires boolean inventory_complete and array items")
        expected_count = integer(coverage["expected_count"], "coverage.expected_count", nullable=True)
        items, ids, dispositions = [], set(), {}
        for raw in coverage["items"]:
            required_item = {"id", "label", "disposition"} | ({"identity_status"} if v2 else set())
            keys(raw, required_item, {"id", "label", "disposition", "reason", "identity_status"}, "coverage item")
            item = {"id": text(raw["id"], "coverage.id"), "label": text(raw["label"], "coverage.label"),
                    "disposition": text(raw["disposition"], "coverage.disposition")}
            if "identity_status" in raw:
                item["identity_status"] = text(raw["identity_status"], "coverage.identity_status")
                if item["identity_status"] not in ("resolved", "section", "local"):
                    raise ValueError("coverage identity_status must be resolved, section, or local")
                if item["identity_status"] == "section" and payload["artifact_type"] != "dashboard_documentation":
                    raise ValueError("section identity applies only to dashboard documentation scope")
                if item["identity_status"] == "local":
                    local_subject_ids.append(item["id"])
            if item["id"] in ids:
                raise ValueError("duplicate coverage item ID")
            ids.add(item["id"])
            if item["disposition"] not in ("documented", "excluded", "unresolved"):
                raise ValueError("invalid coverage disposition")
            if "reason" in raw:
                item["reason"] = text(raw["reason"], "coverage.reason")
            if item["disposition"] != "documented" and "reason" not in item:
                raise ValueError("excluded/unresolved coverage items require a reason")
            dispositions[item["id"]] = item["disposition"]
            counts[item["disposition"]] += 1
            items.append(item)
        counts.update(expected=expected_count, inventoried=len(items))
        if expected_count is not None and expected_count < len(items):
            raise ValueError("coverage exceeds expected inventory count")
        if coverage["inventory_complete"] and expected_count != len(items):
            raise ValueError("complete inventory must reconcile expected_count with listed items")
        record_subjects = {record.get("subject_id") for record in records}
        if None in record_subjects:
            raise ValueError("coverage requires subject_id on every record")
        documented = {key for key, state in dispositions.items() if state == "documented"}
        allowed = {key for key, state in dispositions.items() if state != "excluded"}
        if not documented <= record_subjects or not record_subjects <= allowed:
            raise ValueError("coverage and record subject IDs do not reconcile")
        extension["coverage"] = {"inventory_complete": coverage["inventory_complete"], "expected_count": expected_count, "items": items}
        if "receipt" in coverage:
            raw_receipt = coverage["receipt"]
            keys(raw_receipt, {"source_id", "outcome"}, {"source_id", "outcome"}, "coverage.receipt")
            source_id = text(raw_receipt["source_id"], "coverage.receipt.source_id")
            outcome = text(raw_receipt["outcome"], "coverage.receipt.outcome")
            if outcome not in {"success", "denied", "unknown"}:
                raise ValueError("coverage.receipt.outcome must be success, denied or unknown")
            receipt_source = next((source for source in sources if source["id"] == source_id), None)
            if receipt_source is None or receipt_source["type"] != target["kind"] + "_metadata":
                raise ValueError("inventory receipt must reference metadata for the target kind")
            if any(receipt_source["target"][key] != target[key] for key in ("id", "kind", "server", "site_id")):
                raise ValueError("inventory receipt must reference the same target")
            if outcome != "success" and coverage["inventory_complete"]:
                raise ValueError("unsuccessful inventory receipt cannot establish complete coverage")
            receipt = {"source_id": source_id, "outcome": outcome}
            extension["coverage"]["receipt"] = receipt
        if v2:
            resolved_target = all(target.get(key) is not None for key in ("id", "server", "site_id"))
            complete = (coverage["inventory_complete"] and not counts["unresolved"] and not provenance_gaps and not local_subject_ids and resolved_target
                        and not any(record["status"] == "conflicted" for record in records))
            completion = "complete" if complete else "partial"
    if not sources or (not records and receipt is None):
        completion = "no_evidence"
    elif not records and not (receipt and receipt["outcome"] == "success"
                              and counts["expected"] == 0 and counts["inventoried"] == 0):
        completion = "partial"
    if v2 and any("subject_id" not in record for record in records):
        raise ValueError("version 2 records require subject_id")
    summary = {"completion_status": completion, "coverage": counts, "unresolved_source_identity": sorted(set(provenance_gaps)),
               "local_subject_identity": sorted(local_subject_ids),
               "semantic_support_checked": False,
               "limitations": ["Structure and declared scope only; source support, authorization authenticity, and freshness require independent checks."]}
    return extension, summary


def validate(payload: Any) -> dict[str, Any]:
    require_keys(payload, TOP_KEYS, TOP_KEYS | OPTIONAL_TOP_KEYS, "input")
    version = require_enum(payload.get("schema_version", "1.0"), {"1.0", "2.0"}, "schema_version")
    artifact_type = require_enum(payload["artifact_type"], ARTIFACT_TYPES, "artifact_type")
    query_authorized = payload["query_authorized"]
    if not isinstance(query_authorized, bool):
        raise InputError("query_authorized must be boolean")

    target_raw = payload["target"]
    require_keys(target_raw, TARGET_KEYS, TARGET_KEYS | {"site_id", "server"}, "target")
    target_id = target_raw["id"]
    if target_id is not None:
        target_id = require_text(target_id, "target.id", 128)
    kind = require_enum(target_raw["kind"], TARGET_KINDS, "target.kind")
    target = {"id": target_id, "name": require_text(target_raw["name"], "target.name"), "kind": kind}
    for key in ("site_id", "server"):
        if key in target_raw:
            target[key] = require_text(target_raw[key], f"target.{key}", 2048) if target_raw[key] is not None else None

    if not isinstance(payload["sources"], list) or not isinstance(payload["records"], list):
        raise InputError("sources and records must be arrays")
    sources, source_ids, source_type_by_id = [], set(), {}
    for index, item in enumerate(payload["sources"]):
        label = f"sources[{index}]"
        require_keys(item, SOURCE_KEYS, SOURCE_KEYS | SOURCE_EXTRA_KEYS, label)
        source_id = require_text(item["id"], f"{label}.id", 128)
        if source_id in source_ids:
            raise InputError(f"duplicate source id: {source_id}")
        source_type = require_enum(item["type"], SOURCE_TYPES, f"{label}.type")
        if source_type == "queried_data" and not query_authorized:
            raise InputError("queried_data source requires query_authorized=true")
        source_ids.add(source_id)
        source_type_by_id[source_id] = source_type
        sources.append({"id": source_id, "type": source_type, "scope": require_text(item["scope"], f"{label}.scope"), **{key: item[key] for key in SOURCE_EXTRA_KEYS if key in item}})

    records, record_ids, claims, referenced_sources = [], set(), set(), set()
    for index, item in enumerate(payload["records"]):
        label = f"records[{index}]"
        require_keys(item, RECORD_KEYS - {"note"}, RECORD_KEYS | {"subject_id"}, label)
        record_id = require_text(item["id"], f"{label}.id", 128)
        if record_id in record_ids:
            raise InputError(f"duplicate record id: {record_id}")
        record_ids.add(record_id)
        subject = require_text(item["subject"], f"{label}.subject")
        attribute = require_text(item["attribute"], f"{label}.attribute")
        subject_id = require_text(item["subject_id"], f"{label}.subject_id", 256) if "subject_id" in item else None
        claim_key = (subject_id if subject_id is not None else subject.casefold(), attribute.casefold())
        if claim_key in claims:
            raise InputError(f"duplicate subject/attribute claim: {subject} / {attribute}")
        claims.add(claim_key)
        status = require_enum(item["status"], STATUSES, f"{label}.status")
        # Keep a single ordered list for calculation inputs in v2 documentation.
        is_dependency_list = (
            version == "2.0"
            and status in {"observed", "inferred"}
            and attribute.casefold() in {"inputs", "dependencies"}
            and isinstance(item["value"], list)
            and all(isinstance(field, str) and field.strip() for field in item["value"])
        )
        if not is_dependency_list and not valid_value(item["value"]):
            raise InputError(f"{label}.value must be a finite scalar or an array of at most 20 finite scalars")
        record_sources = item["sources"]
        if not isinstance(record_sources, list) or any(not isinstance(value, str) for value in record_sources):
            raise InputError(f"{label}.sources must be an array of source IDs")
        record_sources = [require_text(value, f"{label}.sources[]", 128) for value in record_sources]
        if len(set(record_sources)) != len(record_sources):
            raise InputError(f"{label}.sources must not contain duplicates")
        unknown_sources = set(record_sources) - source_ids
        if unknown_sources:
            raise InputError(f"{label} references unknown sources: {sorted(unknown_sources)}")
        note = item.get("note")
        if note is not None:
            note = require_text(note, f"{label}.note")
        if status == "observed" and (item["value"] is None or not record_sources):
            raise InputError(f"{label} observed claims require a value and source")
        if status == "inferred" and (item["value"] is None or not record_sources or not note):
            raise InputError(f"{label} inferred claims require a value, source, and note")
        if status == "unknown" and (item["value"] is not None or record_sources or not note):
            raise InputError(f"{label} unknown claims require null value, no sources, and a note")
        if status == "conflicted" and (item["value"] is not None or len(record_sources) < 2 or not note):
            raise InputError(f"{label} conflicted claims require null value, at least two sources, and a note")
        referenced_sources.update(record_sources)
        records.append({"id": record_id, "subject": subject, "attribute": attribute, "value": item["value"], "status": status, "sources": record_sources, **({"subject_id": subject_id} if subject_id is not None else {}), **({"note": note} if note else {})})

    extension, coverage_summary = validate_extended(payload, version, target, sources, records)
    receipt = extension.get("coverage", {}).get("receipt")
    if receipt:
        if receipt["outcome"] != "success" and receipt["source_id"] in referenced_sources:
            raise InputError("an unsuccessful inventory receipt cannot support field claims")
        referenced_sources.add(receipt["source_id"])
    unreferenced = source_ids - referenced_sources
    if unreferenced:
        raise InputError(f"unreferenced sources: {sorted(unreferenced)}")
    return {
        "schema_version": version,
        "artifact_type": artifact_type,
        "query_authorized": query_authorized,
        "target": target,
        "sources": sources,
        "records": records,
        **extension,
        "summary": {
            **coverage_summary,
            "records_by_status": {status: sum(item["status"] == status for item in records) for status in sorted(STATUSES)},
            "sources_by_type": {source_type: sum(item["type"] == source_type for item in sources) for source_type in sorted(set(source_type_by_id.values()))},
        },
    }


def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise InputError(f"non-standard JSON number: {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="evidence ledger JSON")
    parser.add_argument("--pretty", action="store_true", help="indent JSON output")
    parser.add_argument("--require-complete", action="store_true", help="exit 1 unless scope is complete with current-schema provenance and no unresolved/conflicted items")
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig") as handle:
            result = validate(json.load(handle, object_pairs_hook=strict_pairs, parse_constant=reject_constant))
        rendered = json.dumps(result, indent=2 if args.pretty else None, sort_keys=True, allow_nan=False)
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(rendered)
    if args.require_complete and result["summary"]["completion_status"] != "complete":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
