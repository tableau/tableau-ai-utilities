"""Synthetic methodology-2.0 evidence and readiness regressions."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from score_audit import score, strict_json

HERE=Path(__file__).resolve().parent

def fixture():
    return json.loads((HERE/"example-audit.txt").read_text(encoding="utf-8-sig"))

def check(p):
    return p["definitions"][0]["checks"][0]

def passing():
    p=fixture();check(p)["status"]="pass";check(p)["evidence"].update(presence="returned",observed_value="Revenue")
    p["findings"]=[]
    return p

class ContractTests(unittest.TestCase):
    def test_critical_readiness_precedes_score(self):
        r=score(fixture());self.assertEqual(r["overall_score"],90)
        self.assertEqual(r["overall_readiness"],"not_ready")

    def test_evidenced_pass(self):
        r=score(passing());self.assertEqual(r["overall_score"],100)
        self.assertEqual(r["overall_readiness"],"no_critical_findings")

    def test_partial_has_no_numeric_grade(self):
        p=fixture();p["definitions"][0].update(status="partial",reason="Other details unavailable")
        r=score(p);self.assertIsNone(r["definitions"][0]["score"])
        self.assertIsNone(r["overall_score"]);self.assertEqual(r["overall_readiness"],"not_ready")

    def test_inventory_gap_blocks_clean_readiness(self):
        p=passing();p["coverage"].update(inventory_complete=False,limitations=["Page 2 unavailable"])
        r=score(p);self.assertEqual(r["overall_readiness"],"not_assessed")
        self.assertTrue(r["warnings"])

    def test_empty_inventory(self):
        p=fixture();p.update(definitions=[],findings=[])
        r=score(p);self.assertIsNone(r["overall_score"])
        self.assertEqual(r["overall_readiness"],"not_assessed")

    def test_missing_evidence_cannot_score(self):
        p=fixture();check(p).pop("evidence")
        with self.assertRaises(ValueError):score(p)

    def test_missing_required_check(self):
        p=passing();p["definitions"][0]["checks"]=[]
        with self.assertRaises(ValueError):score(p)

    def test_unselected_check(self):
        p=passing();p["definitions"][0]["required_checks"]=[]
        with self.assertRaises(ValueError):score(p)

    def test_empty_ledger_cannot_score(self):
        p=passing();p["definitions"][0].update(required_checks=[],checks=[])
        with self.assertRaisesRegex(ValueError,"applicable"):score(p)

    def test_all_inapplicable_cannot_score(self):
        p=passing();check(p).update(status="not_applicable",reason="Outside chosen policy")
        with self.assertRaisesRegex(ValueError,"applicable"):score(p)

    def test_unassessed_check_cannot_be_assessed(self):
        p=passing();check(p).update(status="not_assessed",reason="Field unavailable")
        with self.assertRaises(ValueError):score(p)

    def test_unknown_check_partial(self):
        p=passing();check(p).update(status="not_assessed",reason="Projected object")
        p["definitions"][0].update(status="partial",reason="Projected object")
        self.assertEqual(score(p)["overall_readiness"],"not_assessed")

    def test_qualified_absence_required(self):
        p=fixture();check(p)["evidence"].pop("complete_object")
        with self.assertRaises(ValueError):score(p)

    def test_duplicate_check(self):
        p=fixture();p["definitions"][0]["checks"].append(deepcopy(check(p)))
        with self.assertRaises(ValueError):score(p)

    def test_failed_check_requires_finding(self):
        p=fixture();p["findings"]=[]
        with self.assertRaises(ValueError):score(p)

    def test_finding_requires_failed_check(self):
        p=fixture();check(p)["status"]="pass"
        with self.assertRaises(ValueError):score(p)

    def test_duplicate_findings_rejected(self):
        p=fixture();p["findings"].append(deepcopy(p["findings"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate scored"):score(p)

    def test_scored_finding_cannot_duplicate_evidence(self):
        p=fixture();p["findings"][0]["evidence"]=deepcopy(check(p)["evidence"])
        with self.assertRaises(ValueError):score(p)

    def test_observation_is_unscored(self):
        p=passing();p["findings"]=[{"definition_id":"def-a","rule_id":"dimension.count","evidence_key":"dimensions","severity":"critical","summary":"One useful dimension","observation":True,"evidence":deepcopy(check(p)["evidence"])}]
        r=score(p);self.assertEqual(r["overall_score"],100)
        self.assertEqual(r["overall_readiness"],"no_critical_findings")

    def test_observation_needs_evidence(self):
        p=passing();p["findings"]=[{"definition_id":"def-a","rule_id":"dimension.count","evidence_key":"dimensions","severity":"low","summary":"One dimension","observation":True}]
        with self.assertRaises(ValueError):score(p)

    def test_empty_observed_name_supported(self):
        p=fixture();p["definitions"][0]["name"]=""
        self.assertEqual(score(p)["definitions"][0]["name"],"")

    def test_whitespace_observed_name_preserved(self):
        p=fixture();p["definitions"][0]["name"]="   "
        self.assertEqual(score(p)["definitions"][0]["name"],"   ")

    def test_coverage_reason_required(self):
        p=passing();p["coverage"]["inventory_complete"]=False
        with self.assertRaises(ValueError):score(p)

    def test_failed_definition_no_findings(self):
        p=fixture();p["definitions"][0].update(status="failed",reason="No access",checks=[]);p["findings"]=[]
        self.assertIsNone(score(p)["overall_score"])

    def test_scope_identity_required(self):
        for field in ("server_id","site_id","scope","observed_at","policy_id","visibility","rule_selection"):
            p=fixture();p["audit_metadata"].pop(field)
            with self.subTest(field=field),self.assertRaises(ValueError):score(p)

    def test_invalid_timestamps(self):
        for value in ("2026-12-08T12:00:00Z","2026-12-07T12:00:00","unknown",[],"0001-01-01T00:00:00+14:00"):
            p=fixture();check(p)["evidence"]["observed_at"]=value
            with self.subTest(value=value),self.assertRaises(ValueError):score(p)

    def test_missing_value_not_same_as_null(self):
        p=fixture();check(p)["evidence"].pop("observed_value")
        with self.assertRaises(ValueError):score(p)

    def test_bad_types_controlled(self):
        for field in ("status","id","required_checks","checks"):
            for value in (None,[],{},True):
                p=fixture();p["definitions"][0][field]=value
                with self.subTest(field=field,value=value),self.assertRaises(ValueError):score(p)

    def test_whitespace_enums_and_ids_rejected(self):
        for field,value in (("status"," partial "),("id"," def-a ")):
            p=fixture();p["definitions"][0][field]=value
            with self.assertRaises(ValueError):score(p)

    def test_strict_json_and_nonfinite(self):
        for data in ('{"x":1,"x":2}','{"x":NaN}','{"x":Infinity}'):
            with self.assertRaises(ValueError):strict_json(data)
        p=fixture();check(p)["evidence"]["observed_value"]=float("nan")
        with self.assertRaises(ValueError):score(p)

    def test_unknown_keys_rejected(self):
        p=fixture();p["definitions"][0]["publish"]=True
        with self.assertRaises(ValueError):score(p)

    def test_population_replication_preserves_score(self):
        p=fixture()
        for i in range(5):
            d=deepcopy(p["definitions"][0]);d["id"]=str(i);p["definitions"].append(d)
            f=deepcopy(p["findings"][0]);f["definition_id"]=str(i);p["findings"].append(f)
        self.assertEqual(score(p)["overall_score"],90)

    def test_legacy_warning(self):
        r=score({"methodology_version":"1.0","definitions":[],"findings":[]})
        self.assertIn("Legacy",r["warnings"][0])

    def test_legacy_bad_status_is_controlled(self):
        for status in ([],{},None,True):
            with self.assertRaises(ValueError):score({"methodology_version":"1.0","definitions":[{"id":"a","name":"a","status":status}],"findings":[]})

    def test_cli_bom_errors_and_version(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"input.txt"
            for data,expected in [(json.dumps(fixture()).encode("utf-8-sig"),0),(b'\xff',2),(b'[]',2),(b'{"x":1,"x":2}',2),(b'{"methodology_version":"1.0","definitions":[],"findings":[]}',2)]:
                path.write_bytes(data)
                r=subprocess.run([sys.executable,str(HERE/"score_audit.py"),str(path),"--require-current"],cwd=d,capture_output=True,text=True)
                self.assertEqual(r.returncode,expected,r.stderr)
                json.loads(r.stdout if expected==0 else r.stderr)
                self.assertNotIn("Traceback",r.stderr)

if __name__ == "__main__":
    unittest.main()
