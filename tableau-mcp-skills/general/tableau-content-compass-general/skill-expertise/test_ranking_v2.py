"""Contract and relevance regressions using synthetic metadata only."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from rank_content import rank, normalize, strict_json

HERE = Path(__file__).resolve().parent

def fixture():
    return json.loads((HERE / "example-input.txt").read_text(encoding="utf-8-sig"))

def first(result):
    return next(item for tier in result["tiers"].values() for item in tier)

def simple(**values):
    candidate = {"id":"a","type":"view","name":"Sales"}
    candidate.update(values)
    return {"query":{"terms":["sales"]},"candidates":[candidate]}

def cohort(counts):
    p = simple(); p["candidates"] = []
    for i,count in enumerate(counts):
        p["candidates"].append({"id":str(i),"type":"view","name":"Sales "+str(i),
          "server_id":"s","site_id":"site","project_id":"p","project":"Same Display",
          "usage_count":count,"usage_semantics":{"metric":"views","period":"cumulative","cohort":"snapshot"}})
    return p

class RankingV2Tests(unittest.TestCase):
    def test_complete_fixture(self):
        result=rank(fixture()); item=first(result)
        self.assertEqual((item["score"],item["tier"]),(85,"High"))
        self.assertEqual(item["missing_concepts"],[])
        self.assertTrue(any("incomplete" in w for w in result["warnings"]))

    def test_auxiliary_signals_cannot_qualify(self):
        p=simple(name="Inventory",has_date_field=True,updated_at="2026-12-01T00:00:00Z")
        p["query"]["temporal"]=True; p["as_of"]="2026-12-07"
        self.assertEqual(rank(p)["qualified_candidates"],0)

    def test_missing_concept_caps_high(self):
        p=simple(description="Sales",fields=["Sales"],tags=["sales"])
        p["query"]["terms"].append("region")
        item=first(rank(p)); self.assertEqual(item["score"],59)
        self.assertEqual(item["missing_concepts"],["region"])

    def test_confirmed_synonym_fills_concept(self):
        p=fixture(); p["candidates"][0]["name"]="Sales by Territory"
        p["candidates"][0]["fields"]=["Sales","Territory"]
        item=first(rank(p)); self.assertEqual(item["missing_concepts"],[])

    def test_unmapped_related_term_does_not_fill_concept(self):
        p=simple(name="Retention",description="Retention",fields=["Retention"],tags=["retention"])
        p["query"]={"terms":["churn"],"synonyms":["retention"]}
        item=first(rank(p)); self.assertLess(item["score"],60)
        self.assertEqual(item["missing_concepts"],["churn"])

    def test_temporal_missing_caps(self):
        p=simple(description="Sales",fields=["Sales"],tags=["sales"])
        p["query"]["temporal"]=True
        self.assertEqual(first(rank(p))["score"],59)

    def test_conflict_caps(self):
        p=fixture(); p["candidates"][0]["conflicts"]=["Excludes the requested segment"]
        self.assertEqual(first(rank(p))["score"],59)

    def test_upstream_fields_do_not_score_or_fill_concepts(self):
        p=simple(name="Overview",fields=["Sales"],fields_scope="upstream",has_date_field=True)
        p["query"]["temporal"]=True
        self.assertEqual(rank(p)["qualified_candidates"],0)

    def test_pulse_name_is_not_extra_definition(self):
        p=simple(type="pulse_metric",pulse_definition="Sales")
        item=first(rank(p)); self.assertEqual(item["score"],30)
        self.assertNotIn("pulse-definition",[s["id"] for s in item["signals"]])

    def test_pulse_real_definition(self):
        p=simple(type="pulse_definition",name="Overview",pulse_definition="Sum of Sales excluding returns")
        self.assertEqual(first(rank(p))["score"],20)

    def test_typed_identity(self):
        p=simple(); c=deepcopy(p["candidates"][0]); c["type"]="workbook"; p["candidates"].append(c)
        self.assertEqual(rank(p)["qualified_candidates"],2)

    def test_site_identity(self):
        p=simple(site_id="one"); c=deepcopy(p["candidates"][0]); c["site_id"]="two"; p["candidates"].append(c)
        self.assertEqual(rank(p)["qualified_candidates"],2)

    def test_project_names_cannot_join_usage(self):
        p=cohort([1,2,3,100])
        for i,c in enumerate(p["candidates"]): c["project_id"]=str(i)
        self.assertEqual(rank(p)["tier_totals"]["Medium"],0)

    def test_usage_windows_cannot_mix(self):
        p=cohort([1,2,3,100]); p["candidates"][3]["usage_semantics"].update(period="windowed",start="2026-12-01T00:00:00Z",end="2026-12-07T00:00:00Z")
        self.assertEqual(rank(p)["tier_totals"]["Medium"],0)

    def test_usage_window_must_be_observable_for_each_cohort_member(self):
        p = fixture()
        p["query"] = {"terms": ["sales"]}
        p["candidates"] = cohort([1, 2, 3, 100])["candidates"]
        for candidate in p["candidates"]:
            candidate["source"] = "synthetic snapshot"
            candidate["usage_semantics"].update(
                period="windowed", start="2026-12-01T00:00:00Z", end="2026-12-07T13:00:00+01:00"
            )
        for name, observations, expected_medium in [
            ("window ends exactly at observation", ["12:00:00"] * 4, 1),
            ("window ends after every observation", ["11:59:59"] * 4, 0),
            ("three eligible observations cannot form a quartile", ["11:59:59"] + ["12:00:00"] * 3, 0),
        ]:
            with self.subTest(name=name):
                for candidate, utc_time in zip(p["candidates"], observations):
                    candidate["observed_at"] = "2026-12-07T" + utc_time + "Z"
                result = rank(p)
                self.assertEqual(result["qualified_candidates"], 4)
                self.assertEqual(result["tier_totals"]["Medium"], expected_medium)
                if expected_medium:
                    self.assertEqual(first(result)["candidate"]["id"], "3")

    def test_all_zero_usage_has_no_bonus(self):
        self.assertEqual(rank(cohort([0,0,0,0]))["tier_totals"]["Medium"],0)

    def test_usage_needs_four(self):
        self.assertEqual(rank(cohort([1,2,100]))["tier_totals"]["Medium"],0)

    def test_equal_usage_ties_are_documented(self):
        self.assertEqual(rank(cohort([1,2,100,100]))["tier_totals"]["Medium"],2)

    def test_unicode_and_compatibility_forms(self):
        for query,name in [("销售","销售"),("café","Café"),("sales","Ｓａｌｅｓ")]:
            p=simple(name=name); p["query"]["terms"]=[query]
            with self.subTest(query=query): self.assertEqual(first(rank(p))["score"],30)
        self.assertNotEqual(normalize("café"),normalize("cafe"))

    def test_substring_does_not_join_distinct_words(self):
        p=simple(name="Sales"); p["query"]["terms"]=["s ales"]
        self.assertEqual(rank(p)["qualified_candidates"],0)

    def test_recency_boundaries(self):
        for updated,score in [("2026-09-08T00:00:00Z",35),("2026-09-07T00:00:00Z",30),("2026-12-08T00:00:00Z",30)]:
            p=simple(updated_at=updated);p["as_of"]="2026-12-07"
            with self.subTest(updated=updated): self.assertEqual(first(rank(p))["score"],score)

    def test_future_timestamp_not_tie_advantage(self):
        p=simple(name="Sales A"); c=deepcopy(p["candidates"][0]); c.update(id="b",name="Sales Z",updated_at="2030-01-01T00:00:00Z")
        p["candidates"].append(c);p["as_of"]="2026-12-07"
        self.assertEqual(first(rank(p))["candidate"]["id"],"a")

    def test_modification_uses_observation_instant_before_recency(self):
        p = fixture()
        p["as_of"] = "2026-12-08"
        candidate = p["candidates"][0]
        candidate["observed_at"] = "2026-12-07T04:00:00-08:00"
        for updated, expected_score in [
            ("2026-12-07T12:59:59+01:00", 90),
            ("2026-12-07T13:00:00+01:00", 90),
            ("2026-12-07T13:00:01+01:00", 85),
            ("2026-12-08T00:00:00Z", 85),
        ]:
            with self.subTest(updated=updated):
                candidate["updated_at"] = updated
                item = first(rank(p))
                self.assertEqual(item["score"], expected_score)
                self.assertEqual("recent" in [s["id"] for s in item["signals"]], expected_score == 90)

    def test_post_observation_modification_cannot_break_an_equal_score(self):
        p = fixture()
        p["as_of"] = "2026-12-07"
        a = p["candidates"][0]
        a.update(id="a", observed_at="2026-01-01T12:00:00Z")
        b = dict(a, id="b", updated_at="2026-01-02T12:00:00Z")
        p["candidates"] = [b, a]
        items = rank(p)["tiers"]["High"]
        self.assertEqual([i["score"] for i in items], [85, 85])
        self.assertEqual([i["candidate"]["id"] for i in items], ["a", "b"])

    def test_naive_timestamp_rejected(self):
        with self.assertRaisesRegex(ValueError,"timezone"): rank(simple(updated_at="2026-12-01T12:00:00"))

    def test_exact_ties_order_by_id(self):
        p=simple(); c=deepcopy(p["candidates"][0]);c["id"]="b";p["candidates"].insert(0,c)
        expected=rank(p);p["candidates"].reverse()
        self.assertEqual(expected,rank(p)); self.assertEqual(first(expected)["candidate"]["id"],"a")

    def test_query_order_does_not_change_evidence(self):
        p=fixture();expected=rank(p)["tiers"];p["query"]["terms"].reverse()
        self.assertEqual(rank(p)["tiers"],expected)

    def test_raw_fields_and_unknown_data_not_exported(self):
        p=fixture();p["candidates"][0]["unrelated_secret"]="do not echo"
        text=json.dumps(rank(p))
        self.assertNotIn("do not echo",text);self.assertNotIn('"fields"',text)

    def test_unknown_query_and_search_properties_are_not_exported(self):
        p = fixture()
        expected_query = deepcopy(p["query"])
        expected_search = deepcopy(p["search"])
        p["query"]["reviewer_note"] = "unrelated query detail"
        p["search"]["operator_note"] = {"detail": "unrelated search detail"}
        result = rank(p)
        self.assertEqual(result["query"], expected_query)
        self.assertEqual(result["search"], expected_search)
        self.assertNotIn("unrelated", json.dumps(result))

    def test_url_validation(self):
        for url in ("javascript:alert(1)","file:///tmp/a","https://user:pass@example.com/a","https://example.com/a\n", "//example.com/a"):
            with self.subTest(url=url),self.assertRaises(ValueError):rank(simple(url=url))

    def test_schema_provenance_required(self):
        for field in ("server_id","site_id","source","observed_at"):
            p=fixture();p["candidates"][0].pop(field)
            with self.subTest(field=field),self.assertRaises(ValueError):rank(p)

    def test_url_control_and_invalid_ports(self):
        for url in ("https://example.com/a\x7f", "https://example.com/a\x80", "https://example.com:abc/a", "https://example.com:65536/a"):
            with self.subTest(url=url),self.assertRaises(ValueError):rank(simple(url=url))

    def test_schema_field_scope_required(self):
        p=fixture();p["candidates"][0].pop("fields_scope")
        with self.assertRaises(ValueError):rank(p)

    def test_schema_incomplete_reason_required(self):
        p=fixture();p["search"]["limitations"]=[]
        with self.assertRaises(ValueError):rank(p)

    def test_empty_results_are_not_coverage_proof(self):
        p=fixture();p["candidates"]=[]
        result=rank(p);self.assertEqual(result["qualified_candidates"],0)
        self.assertIn("semantic review",result["coverage_status"])

    def test_root_and_enum_types(self):
        for value in (None,[],True,1,"text"):
            with self.subTest(value=value),self.assertRaises(ValueError):rank(value)
        for value in (None,[],{},True):
            p=simple(type=value)
            with self.subTest(value=value),self.assertRaises(ValueError):rank(p)

    def test_nonfinite_and_duplicate_json(self):
        for text in ('{"a":1,"a":2}','{"a":NaN}','{"a":Infinity}'):
            with self.subTest(text=text),self.assertRaises(ValueError):strict_json(text)
        p=simple(extra=float("nan"))
        with self.assertRaises(ValueError):rank(p)

    def test_invalid_query_values(self):
        for field,value in [("terms",[]),("terms",[{}]),("temporal",1),("concept_synonyms",[]),("concept_synonyms",{"unknown":["sales"]})]:
            p=simple();p["query"][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):rank(p)

    def test_date_format_and_schema_version(self):
        for value in ("20261207","2026-W49-1","tomorrow",1):
            p=simple();p["as_of"]=value
            with self.subTest(value=value),self.assertRaises(ValueError):rank(p)
        for value in (True,3,"2",[]):
            p=simple();p["schema_version"]=value
            with self.subTest(value=value),self.assertRaises(ValueError):rank(p)

    def test_cli_bom_error_and_output_protection(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/"input.txt"; output=Path(d)/"output.txt"
            source.write_text(json.dumps(fixture()),encoding="utf-8-sig")
            command=[sys.executable,str(HERE/"rank_content.py"),str(source),"--require-current"]
            run=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr);json.loads(run.stdout)
            output.write_text("original")
            run=subprocess.run(command+["--output",str(output)],capture_output=True,text=True)
            self.assertEqual(run.returncode,2);self.assertEqual(output.read_text(),"original")
            run=subprocess.run(command+["--output",str(output),"--force"],capture_output=True,text=True)
            self.assertEqual(run.returncode,0);json.loads(output.read_text())
            original=source.read_bytes()
            run=subprocess.run(command+["--output",str(source),"--force"],capture_output=True,text=True)
            self.assertEqual(run.returncode,2);self.assertEqual(source.read_bytes(),original)
            for content in (b'\xff',b'[]',b'{"a":1,"a":2}'):
                source.write_bytes(content)
                run=subprocess.run(command,capture_output=True,text=True)
                self.assertEqual(run.returncode,2);json.loads(run.stderr)
                self.assertNotIn("Traceback",run.stderr)

    def test_cli_legacy_requires_explicit_compatibility(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/"input.txt";source.write_text(json.dumps(simple()))
            run=subprocess.run([sys.executable,str(HERE/"rank_content.py"),str(source),"--require-current"],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)

if __name__ == "__main__":
    unittest.main()
