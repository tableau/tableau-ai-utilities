"""Synthetic contract and CLI regressions; no Tableau access required."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from score_governance import score_scan, strict_json, grade

HERE = Path(__file__).resolve().parent

def fixture():
    return json.loads((HERE / "example-scan.txt").read_text(encoding="utf-8-sig"))

def check(p):
    return p["entities"][0]["assessments"]["metadata"]["checks"][0]

class ContractTests(unittest.TestCase):
    def test_fixture(self):
        r = score_scan(fixture())
        self.assertEqual((r["score"], r["grade"]), (90, "A-"))
        self.assertEqual(r["warnings"], [])

    def test_verified_pass(self):
        p = fixture(); check(p)["status"] = "pass"
        check(p)["evidence"]["observed_value"] = "Purpose and owner"
        p["findings"] = []
        self.assertEqual(score_scan(p)["score"], 100)

    def test_different_types_same_id(self):
        p = fixture(); e = deepcopy(p["entities"][0]); e["type"] = "datasource"
        p["entities"].append(e)
        f = deepcopy(p["findings"][0]); f["entity_type"] = "datasource"; p["findings"].append(f)
        self.assertEqual(score_scan(p)["included_entities"], 2)

    def test_duplicate_typed_id(self):
        p = fixture(); p["entities"].append(deepcopy(p["entities"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate entity"): score_scan(p)

    def test_no_evidence_no_clean_score(self):
        p = fixture(); check(p).pop("evidence")
        with self.assertRaises(ValueError): score_scan(p)

    def test_failed_check_cannot_disappear(self):
        p = fixture(); p["findings"] = []
        with self.assertRaisesRegex(ValueError, "failed checks"): score_scan(p)

    def test_finding_requires_failed_check(self):
        p = fixture(); check(p)["status"] = "pass"
        with self.assertRaisesRegex(ValueError, "matching failed"): score_scan(p)

    def test_unassessed_cannot_score(self):
        p = fixture(); check(p).update(status="not_assessed", reason="field absent")
        p["findings"] = []
        with self.assertRaisesRegex(ValueError, "unassessed check"): score_scan(p)

    def test_all_inapplicable_cannot_score(self):
        p = fixture(); check(p).update(status="not_applicable", reason="policy")
        p["findings"] = []
        with self.assertRaisesRegex(ValueError, "applicable check"): score_scan(p)

    def test_partial_visible_not_scored(self):
        p = fixture(); e = p["entities"][0]
        e.update(status="partial", include_in_score=False, exclusion_reason="incomplete checks")
        e["assessments"]["metadata"].update(status="partial", reason="other selected check unavailable")
        r = score_scan(p)
        self.assertIsNone(r["score"]); self.assertIsNone(r["grade"])
        self.assertEqual(r["severity_counts"]["LOW"], 1)
        self.assertEqual(r["excluded_entities"], 1)

    def test_empty_inventory(self):
        p = fixture(); p.update(entities=[], findings=[])
        r = score_scan(p); self.assertIsNone(r["score"])

    def test_failed_unenriched_record(self):
        p = fixture(); e = p["entities"][0]
        e.update(status="failed", include_in_score=False, exclusion_reason="read failed", applicable_domains=[], assessments={})
        p["findings"] = []
        self.assertEqual(score_scan(p)["coverage"], {"failed": 1})

    def test_partial_inventory_warning(self):
        p = fixture(); p["coverage"].update(inventory_complete_for_visible_scope=False, limitations=["page 2 failed"])
        self.assertIn("Inventory incomplete", score_scan(p)["warnings"][0])

    def test_partial_inventory_requires_reason(self):
        p = fixture(); p["coverage"]["inventory_complete_for_visible_scope"] = False
        with self.assertRaises(ValueError): score_scan(p)

    def test_excluded_assessed_requires_reason(self):
        p = fixture(); p["entities"][0]["include_in_score"] = False
        with self.assertRaisesRegex(ValueError, "exclusion_reason"): score_scan(p)

    def test_malformed_roots(self):
        for value in (None, [], 1, "scan", True):
            with self.subTest(value=value), self.assertRaises(ValueError): score_scan(value)

    def test_malformed_entity_values(self):
        for field in ("status", "type", "id", "applicable_domains", "include_in_score", "assessments"):
            for value in (None, [], {}, 1):
                p = fixture(); p["entities"][0][field] = value
                with self.subTest(field=field,value=value), self.assertRaises(ValueError): score_scan(p)

    def test_malformed_finding_values(self):
        for field in ("entity_id", "entity_type", "domain", "rule_id", "severity"):
            for value in (None, [], {}, 1):
                p = fixture(); p["findings"][0][field] = value
                with self.subTest(field=field,value=value), self.assertRaises(ValueError): score_scan(p)

    def test_duplicate_domain(self):
        p = fixture(); p["entities"][0]["applicable_domains"].append("metadata")
        with self.assertRaises(ValueError): score_scan(p)

    def test_nested_domain(self):
        p = fixture(); p["entities"][0]["applicable_domains"] = [["metadata"]]
        with self.assertRaises(ValueError): score_scan(p)

    def test_invalid_evidence_times(self):
        for value in ("yesterday", "2026-12-07T12:00:00", "2026-12-08T12:00:00Z"):
            p = fixture(); check(p)["evidence"]["observed_at"] = value
            with self.subTest(value=value), self.assertRaises(ValueError): score_scan(p)

    def test_missing_observed_value(self):
        p = fixture(); check(p)["evidence"].pop("observed_value")
        with self.assertRaises(ValueError): score_scan(p)

    def test_duplicate_checks(self):
        p = fixture(); p["entities"][0]["assessments"]["metadata"]["checks"].append(deepcopy(check(p)))
        with self.assertRaises(ValueError): score_scan(p)

    def test_nonfinite_rejected(self):
        for value in (float("nan"), float("inf"), -float("inf")):
            p = fixture(); check(p)["evidence"]["observed_value"] = value
            with self.assertRaises(ValueError): score_scan(p)

    def test_duplicate_json_keys(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON"): strict_json('{"a":1,"a":2}')

    def test_nonfinite_json(self):
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.assertRaises(ValueError): strict_json('{"a":'+value+'}')

    def test_legacy_explicit_warning(self):
        r = score_scan({"entities":[],"findings":[]})
        self.assertIn("Legacy",r["warnings"][0])

    def test_unknown_schema(self):
        for version in (0, 3, True, "2", []):
            p = fixture(); p["schema_version"] = version
            with self.assertRaises(ValueError): score_scan(p)

    def test_grade_invalid(self):
        for value in (-1, 101, float("nan"), float("inf"), True, "90"):
            with self.assertRaises(ValueError): grade(value)

    def test_order_invariance(self):
        p = fixture(); e = deepcopy(p["entities"][0]); e["id"] = "b"
        e["assessments"]["metadata"]["checks"][0]["status"] = "pass"
        p["entities"].append(e); expected = score_scan(p)
        p["entities"].reverse(); self.assertEqual(score_scan(p), expected)

    def test_population_replication_invariance(self):
        p = fixture()
        for i in range(20):
            e = deepcopy(p["entities"][0]); e["id"] = str(i); p["entities"].append(e)
            f = deepcopy(p["findings"][0]); f["entity_id"] = str(i); p["findings"].append(f)
        self.assertEqual(score_scan(p)["score"], 90)

    def test_no_intermediate_rounding(self):
        # One entity 100/3, the other 0: exact overall 16.67, not 16.66.
        p = {"entities":[],"findings":[]}
        for eid,domains in [("a",["metadata","naming","adoption"]),("b",["metadata"])]:
            p["entities"].append({"id":eid,"status":"assessed","include_in_score":True,"applicable_domains":domains})
        for eid,domain in [("a","metadata"),("a","naming"),("b","metadata")]:
            p["findings"].append({"entity_id":eid,"domain":domain,"rule_id":"x","severity":"CRITICAL"})
        self.assertEqual(score_scan(p)["score"],16.67)

    def test_cli_utf8_bom_and_errors(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"scan.txt"
            for content, expected in [(json.dumps(fixture()),0),('[]',2),('{"x":1,"x":2}',2),('{"x":NaN}',2)]:
                path.write_text(content,encoding="utf-8-sig")
                run = subprocess.run([sys.executable,str(HERE/"score_governance.py"),str(path),"--require-current"],capture_output=True,text=True)
                self.assertEqual(run.returncode,expected,run.stderr)
                self.assertNotIn("Traceback",run.stderr)
                json.loads(run.stdout if expected==0 else run.stderr)

    def test_cli_rejects_legacy_current_flag(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"scan.txt"; path.write_text('{"entities":[],"findings":[]}')
            run=subprocess.run([sys.executable,str(HERE/"score_governance.py"),str(path),"--require-current"],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)

if __name__ == "__main__":
    unittest.main()
