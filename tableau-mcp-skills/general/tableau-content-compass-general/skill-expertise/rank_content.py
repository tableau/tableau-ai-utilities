#!/usr/bin/env python3
"""Rank normalized Tableau content metadata against a business query."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from urllib.parse import urlsplit
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any


CONTENT_TYPES = {"view", "workbook", "datasource", "project", "pulse_metric", "pulse_definition"}
TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


def normalize(value: str) -> str:
    return " ".join(TOKEN_RE.findall(unicodedata.normalize("NFKC", value).casefold()))


def phrases(values: Any, label: str, required: bool = False) -> list[str]:
    if values is None and not required:
        return []
    if not isinstance(values, list) or any(not isinstance(item, str) or not normalize(item) for item in values):
        raise ValueError(f"{label} must be a list of non-empty strings")
    normalized = sorted(set(normalize(item) for item in values))
    if required and not normalized:
        raise ValueError(f"{label} must not be empty")
    return normalized


def word_match(text: str, phrase: str) -> bool:
    return f" {phrase} " in f" {normalize(text)} "


def substring_match(text: str, phrase: str) -> bool:
    return phrase in normalize(text)


def parse_timestamp(value: Any, label: str) -> datetime | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO-8601 string") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{label} requires an explicit timezone")
    try:
        return parsed.astimezone(timezone.utc)
    except OverflowError as exc:
        raise ValueError(f"{label} is outside the supported UTC range") from exc


def field_names(candidate: dict[str, Any], label: str) -> list[str]:
    values = candidate.get("fields", [])
    if not isinstance(values, list):
        raise ValueError(f"{label}.fields must be a list")
    names = []
    for index, value in enumerate(values):
        if isinstance(value, str):
            name = value
        elif isinstance(value, dict) and isinstance(value.get("name"), str):
            name = value["name"]
        else:
            raise ValueError(f"{label}.fields[{index}] must be a string or object with a string name")
        if normalize(name):
            names.append(name)
    return names


def validate_candidate(candidate: Any, index: int) -> dict[str, Any]:
    label = f"candidates[{index}]"
    if not isinstance(candidate, dict):
        raise ValueError(f"{label} must be an object")
    for key in ("id", "type", "name"):
        if not isinstance(candidate.get(key), str) or not candidate[key].strip():
            raise ValueError(f"{label}.{key} must be a non-empty string")
    if candidate["type"] not in CONTENT_TYPES:
        raise ValueError(f"{label}.type must be one of {sorted(CONTENT_TYPES)}")
    for key in ("description", "project", "project_id", "workbook", "owner", "url", "server_id", "site_id", "source", "pulse_definition", "definition_id", "metric_filters", "time_context"):
        if key in candidate and candidate[key] is not None and not isinstance(candidate[key], str):
            raise ValueError(f"{label}.{key} must be a string")
    url = candidate.get("url")
    if url:
        try:
            parsed_url = urlsplit(url)
            parsed_url.port  # Validate optional port syntax/range as well as hostname.
            if parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname or parsed_url.username or parsed_url.password or any(c.isspace() or unicodedata.category(c) == "Cc" for c in url):
                raise ValueError("unsafe URL")
        except ValueError as exc:
            raise ValueError(f"{label}.url must be an http/https URL without credentials or whitespace") from exc
    if "fields_scope" in candidate and candidate["fields_scope"] not in ("candidate", "upstream"):
        raise ValueError(f"{label}.fields_scope must be candidate or upstream")
    conflicts = candidate.get("conflicts", [])
    if not isinstance(conflicts, list) or any(not isinstance(x, str) or not x.strip() for x in conflicts):
        raise ValueError(f"{label}.conflicts must be a list of nonempty strings")
    tags = candidate.get("tags", [])
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise ValueError(f"{label}.tags must be a list of strings")
    for key in ("has_date_field", "certified"):
        if key in candidate and not isinstance(candidate[key], bool):
            raise ValueError(f"{label}.{key} must be boolean")
    usage = candidate.get("usage_count")
    if usage is not None and (isinstance(usage, bool) or not isinstance(usage, int) or usage < 0):
        raise ValueError(f"{label}.usage_count must be a non-negative integer")
    candidate = dict(candidate)
    candidate["_fields"] = field_names(candidate, label)
    candidate["_updated"] = parse_timestamp(candidate.get("updated_at"), f"{label}.updated_at")
    candidate["_observed"] = parse_timestamp(candidate.get("observed_at"), f"{label}.observed_at")
    candidate["_usage_key"] = usage_semantics(candidate)
    return candidate


def usage_semantics(candidate):
    """Return a comparable observed cohort, or None when semantics are missing."""
    semantics = candidate.get("usage_semantics")
    if semantics is None:
        return None
    if not isinstance(semantics, dict):
        raise ValueError("usage_semantics must be an object")
    for key in ("metric", "period", "cohort"):
        if not isinstance(semantics.get(key), str) or not semantics[key].strip():
            raise ValueError(f"usage_semantics.{key} is required")
    if semantics["period"] not in {"cumulative", "windowed"}:
        raise ValueError("usage_semantics.period must be cumulative or windowed")
    if semantics["period"] == "windowed":
        start = parse_timestamp(semantics.get("start"), "usage_semantics.start")
        end = parse_timestamp(semantics.get("end"), "usage_semantics.end")
        if start is None or end is None or start >= end:
            raise ValueError("usage window requires start < end")
        if candidate["_observed"] is not None and end > candidate["_observed"]:
            return None
        period = (start.isoformat(), end.isoformat())
    else:
        period = ("cumulative",)
    identity = tuple(candidate.get(k) for k in ("server_id", "site_id", "project_id"))
    if not all(isinstance(v, str) and v.strip() for v in identity):
        return None
    return (*identity, semantics["metric"], semantics["cohort"], *period)


def usage_thresholds(candidates):
    groups = defaultdict(list)
    for candidate in candidates:
        key = candidate["_usage_key"]
        if candidate["type"] == "view" and candidate.get("usage_count") is not None and key:
            groups[key].append(candidate["usage_count"])
    thresholds = {}
    for key, values in groups.items():
        if len(values) >= 4 and max(values) > 0:
            ordered = sorted(values, reverse=True)
            thresholds[key] = ordered[math.ceil(len(ordered) * 0.25) - 1]
    return thresholds


def signal(signal_id: str, points: int, evidence: str) -> dict[str, Any]:
    return {"id": signal_id, "points": points, "evidence": evidence}


def rank(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("input must be an object")
    try:
        json.dumps(payload, allow_nan=False)
    except (ValueError, TypeError, RecursionError) as exc:
        raise ValueError("input must contain only finite JSON values") from exc
    version = payload.get("schema_version", 1)
    if type(version) is not int or version not in (1, 2):
        raise ValueError("unsupported schema_version")
    query = payload.get("query")
    if not isinstance(query, dict):
        raise ValueError("query must be an object")
    terms = phrases(query.get("terms"), "query.terms", required=True)
    synonyms = phrases(query.get("synonyms"), "query.synonyms")
    implied = phrases(query.get("implied_terms"), "query.implied_terms")
    related_map = query.get("concept_synonyms", {})
    if not isinstance(related_map, dict):
        raise ValueError("query.concept_synonyms must be an object")
    concept_synonyms = {}
    for key, values in related_map.items():
        if not isinstance(key, str) or normalize(key) not in terms:
            raise ValueError("concept_synonyms keys must be primary terms")
        normalized_key = normalize(key)
        if normalized_key in concept_synonyms:
            raise ValueError("duplicate normalized concept_synonyms key")
        concept_synonyms[normalized_key] = phrases(values, "concept_synonyms values", required=True)
    synonyms = sorted(set(synonyms + [v for values in concept_synonyms.values() for v in values]))
    temporal = query.get("temporal", False)
    if not isinstance(temporal, bool):
        raise ValueError("query.temporal must be boolean")

    max_per_tier = payload.get("max_per_tier", 3)
    if isinstance(max_per_tier, bool) or not isinstance(max_per_tier, int) or not 1 <= max_per_tier <= 3:
        raise ValueError("max_per_tier must be an integer from 1 to 3")

    as_of_value = payload.get("as_of")
    as_of: date | None = None
    if as_of_value is not None:
        if not isinstance(as_of_value, str):
            raise ValueError("as_of must be YYYY-MM-DD")
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", as_of_value):
                raise ValueError("invalid date format")
            as_of = date.fromisoformat(as_of_value)
        except ValueError as exc:
            raise ValueError("as_of must be YYYY-MM-DD") from exc

    raw_candidates = payload.get("candidates")
    if not isinstance(raw_candidates, list):
        raise ValueError("candidates must be a list")
    candidates = [validate_candidate(item, index) for index, item in enumerate(raw_candidates)]
    def identity(candidate):
        return tuple(candidate.get(key) or "" for key in ("server_id", "site_id", "type", "id"))
    ids = [identity(candidate) for candidate in candidates]
    if len(ids) != len(set(ids)):
        raise ValueError("candidate ids must be unique within server/site/type; merge duplicate evidence before ranking")
    if version == 2:
        if as_of is None:
            raise ValueError("schema 2 requires as_of")
        search = payload.get("search")
        if not isinstance(search, dict) or not isinstance(search.get("scope"), str) or not search["scope"].strip():
            raise ValueError("schema 2 requires search.scope")
        if type(search.get("complete")) is not bool:
            raise ValueError("search.complete must be boolean")
        limitations = search.get("limitations")
        if not isinstance(limitations, list) or any(not isinstance(x, str) or not x.strip() for x in limitations):
            raise ValueError("search.limitations must be a string array")
        if not search["complete"] and not limitations:
            raise ValueError("incomplete search requires a limitation")
        for candidate in candidates:
            for field in ("server_id", "site_id", "source"):
                if not isinstance(candidate.get(field), str) or not candidate[field].strip():
                    raise ValueError(f"schema 2 candidate requires {field}")
            if candidate["_observed"] is None or candidate["_observed"].date() > as_of:
                raise ValueError("schema 2 requires observed_at no later than as_of")
            if candidate.get("fields") and "fields_scope" not in candidate:
                raise ValueError("schema 2 field evidence requires fields_scope")

    thresholds = usage_thresholds(candidates)
    ranked = []
    warnings = []
    if version == 1:
        warnings.append("Legacy input: scope and evidence provenance are not validated; use schema 2 for delivery.")
    if version == 2 and not payload["search"]["complete"]:
        warnings.append("Search is incomplete; no confirmed gap can be inferred.")
    if any(c.get("usage_count") is not None and c["_usage_key"] is None for c in candidates):
        warnings.append("Unqualified usage omitted from ranking; check metric/cohort/project identity and whether the window ended by observation time.")
    if any(c.get("fields_scope") == "upstream" for c in candidates):
        warnings.append("Upstream fields are discovery leads, not evidence that a view uses those fields.")
    if as_of is None and any(candidate["_updated"] is not None for candidate in candidates):
        warnings.append("as_of omitted; recency signal was not applied")
    for candidate in candidates:
        updated = candidate["_updated"]
        observed = candidate["_observed"]
        if updated is not None and ((observed is not None and updated > observed)
                                    or (as_of is not None and updated.date() > as_of)):
            candidate["_updated"] = None
            warning = "Future modification timestamps omitted from recency and tie ordering."
            if warning not in warnings:
                warnings.append(warning)

    for candidate in candidates:
        signals = []
        name = candidate["name"]
        primary_boundary = next((term for term in terms if word_match(name, term)), None)
        primary_substring = next((term for term in terms if substring_match(name, term)), None)
        synonym_boundary = next((term for term in synonyms if word_match(name, term)), None)
        if primary_boundary:
            signals.append(signal("name-primary-word", 30, f"name matches '{primary_boundary}' at a word boundary"))
        elif primary_substring:
            signals.append(signal("name-primary-substring", 15, f"name contains '{primary_substring}' as a substring"))
        elif synonym_boundary:
            signals.append(signal("name-synonym-word", 15, f"name matches related term '{synonym_boundary}'"))

        primary_field = next(
            (term for term in terms if any(word_match(field, term) for field in (candidate["_fields"] if candidate.get("fields_scope", "candidate") == "candidate" else []))),
            None,
        )
        related_field = next(
            (term for term in implied + synonyms if any(word_match(field, term) for field in (candidate["_fields"] if candidate.get("fields_scope", "candidate") == "candidate" else []))),
            None,
        )
        if primary_field:
            signals.append(signal("field-primary", 25, f"field metadata matches '{primary_field}'"))
        elif related_field:
            signals.append(signal("field-related", 15, f"field metadata matches related term '{related_field}'"))

        description = candidate.get("description") or ""
        if any(word_match(description, term) for term in terms + synonyms):
            signals.append(signal("description", 20, "description matches the query concepts"))

        tags = candidate.get("tags", [])
        if any(word_match(tag, term) for tag in tags for term in terms + synonyms):
            signals.append(signal("tag", 10, "tag metadata matches the query concepts"))

        definition = candidate.get("pulse_definition") or ""
        other_evidence = [name, description, *candidate["_fields"], *tags]
        if candidate["type"] in {"pulse_metric", "pulse_definition"} and normalize(definition) and normalize(definition) not in {normalize(v) for v in other_evidence} and any(
            word_match(definition, term) for term in terms + synonyms + implied
        ):
            signals.append(signal("pulse-definition", 20, "distinct returned Pulse definition matches a query concept"))

        substantive = bool(signals)
        if not substantive:
            continue
        direct_fields = candidate["_fields"] if candidate.get("fields_scope", "candidate") == "candidate" else []
        concept_evidence = [name, description, *tags, *direct_fields, definition if candidate["type"] in {"pulse_metric", "pulse_definition"} else ""]
        matched = [term for term in terms if any(word_match(value, phrase)
                   for value in concept_evidence for phrase in [term, *concept_synonyms.get(term, [])])]
        missing = sorted(set(terms) - set(matched))
        temporal_supported = candidate.get("has_date_field", False) and candidate.get("fields_scope") != "upstream"
        if temporal and temporal_supported:
            signals.append(signal("temporal", 10, "returned date capability supports temporal exploration, not a specific period/grain"))

        project_key = candidate["_usage_key"]
        if (
            candidate["type"] == "view"
            and project_key in thresholds
            and candidate.get("usage_count") is not None
            and candidate["usage_count"] > 0
            and candidate["usage_count"] >= thresholds[project_key]
        ):
            signals.append(signal("usage-top-quartile", 5, "usage is in the top quartile of observed comparable project views; not a site-wide or recent-adoption claim"))

        updated = candidate["_updated"]
        if as_of is not None and updated is not None:
            age = (as_of - updated.date()).days
            if 0 <= age <= 90:
                signals.append(signal("recent", 5, f"updated {age} days before as_of"))

        raw_score = min(100, sum(item["points"] for item in signals))
        # High requires all primary concepts and requested temporal capability.
        cap_reason = None
        if missing or (temporal and not temporal_supported) or candidate.get("conflicts"):
            cap_reason = "Primary concepts, temporal capability, or conflicting metadata require review."
        score = min(raw_score, 59) if cap_reason else raw_score
        if score < 15:
            continue
        tier = "High" if score >= 60 else "Medium" if score >= 35 else "Low"
        top_signals = sorted(signals, key=lambda item: (-item["points"], item["id"]))[:2]
        allowed = {"id", "type", "name", "project", "project_id", "workbook", "owner", "url", "server_id", "site_id", "source", "observed_at", "definition_id", "metric_filters", "time_context"}
        public_candidate = {key: value for key, value in candidate.items() if key in allowed}
        ranked.append({
            "candidate": public_candidate,
            "score": score,
            "tier": tier,
            "signals": signals,
            "top_signals": top_signals,
            "raw_score": raw_score,
            "matched_concepts": matched,
            "missing_concepts": missing,
            "cap_reason": cap_reason,
            "conflicts": candidate.get("conflicts", []),
            "_updated_sort": updated if updated is not None and as_of is not None and updated.date() <= as_of else None,
            "_usage_bonus": any(x["id"] == "usage-top-quartile" for x in signals),
        })

    # No raw usage-count comparison across incompatible cohorts. Use the small,
    # comparable-cohort bonus, then valid recency and deterministic identity.
    ranked.sort(key=lambda item: (item["candidate"]["name"].casefold(), identity(item["candidate"])))
    ranked.sort(key=lambda item: item["_updated_sort"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    ranked.sort(key=lambda item: item["_usage_bonus"], reverse=True)
    ranked.sort(key=lambda item: item["score"], reverse=True)
    for item in ranked:
        item.pop("_updated_sort")
        item.pop("_usage_bonus")
    tiers = {"High": [], "Medium": [], "Low": []}
    tier_totals = {"High": 0, "Medium": 0, "Low": 0}
    for item in ranked:
        tier_totals[item["tier"]] += 1
        if len(tiers[item["tier"]]) < max_per_tier:
            tiers[item["tier"]].append(item)

    # Legacy inputs may omit the search object or contain fields with no schema.
    public_search = None
    if isinstance(payload.get("search"), dict):
        search = payload["search"]
        public_search = {}
        if isinstance(search.get("scope"), str):
            public_search["scope"] = search["scope"]
        if isinstance(search.get("complete"), bool):
            public_search["complete"] = search["complete"]
        limitations = search.get("limitations")
        if isinstance(limitations, list) and all(isinstance(item, str) for item in limitations):
            public_search["limitations"] = limitations

    return {
        "schema_version": version,
        "query": {key: query[key] for key in ("terms", "synonyms", "implied_terms", "concept_synonyms", "temporal") if key in query},
        "search": public_search,
        "coverage_status": "Requires semantic review; ranking is not coverage verification",
        "total_candidates": len(candidates),
        "qualified_candidates": len(ranked),
        "hidden_candidates": len(candidates) - len(ranked),
        "displayed_candidates": sum(len(items) for items in tiers.values()),
        "tier_totals": tier_totals,
        "tiers": tiers,
        "warnings": warnings,
    }


def strict_json(text):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError(f"duplicate JSON key: {key}")
            value[key] = item
        return value
    def constant(value):
        raise ValueError(f"non-finite JSON value: {value}")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="normalized candidate JSON")
    parser.add_argument("--output", help="optional output JSON path")
    parser.add_argument("--force", action="store_true", help="replace an existing output, never the input")
    parser.add_argument("--require-current", action="store_true", help="require schema 2 provenance")
    args = parser.parse_args()
    try:
        source = Path(args.input).resolve()
        payload = strict_json(source.read_text(encoding="utf-8-sig"))
        result = rank(payload)
        if args.require_current and result["schema_version"] != 2:
            raise ValueError("schema 2 is required")
        rendered = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            target = Path(args.output).resolve()
            if target == source or (target.exists() and target.samefile(source)):
                raise ValueError("output must not overwrite input")
            with target.open("w" if args.force else "x", encoding="utf-8") as stream:
                stream.write(rendered)
        else:
            print(rendered, end="")
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
