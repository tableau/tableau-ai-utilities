import json
import copy
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "validate_evidence.py"
sys.path.insert(0, str(SCRIPT.parent))
from validate_evidence import validate


def valid_payload():
    return {
        "artifact_type": "dashboard_documentation",
        "query_authorized": False,
        "target": {"id": "v1", "name": "Sales", "kind": "view"},
        "sources": [{"id": "img", "type": "view_image", "scope": "default render"}],
        "records": [
            {"id": "r1", "subject": "dashboard", "attribute": "title", "value": "Sales", "status": "observed", "sources": ["img"]},
            {"id": "r2", "subject": "dashboard", "attribute": "audience", "value": "managers", "status": "inferred", "sources": ["img"], "note": "KPI emphasis"},
            {"id": "r3", "subject": "dashboard", "attribute": "refresh cadence", "value": None, "status": "unknown", "sources": [], "note": "not exposed"},
        ],
    }


def v2_payload():
    value = valid_payload()
    value.update(schema_version="2.0", query_authorizations=[], coverage={"inventory_complete": True, "expected_count": 1,
        "items": [{"id": "view:v1", "label": "Sales", "disposition": "documented", "identity_status": "resolved"}]})
    value["target"].update(site_id="site-A", server="https://example.invalid")
    value["sources"][0].update(locator="fixture:render", retrieved_at="2026-12-07T12:00:00Z", revision="rev1",
        target={"id": "v1", "kind": "view", "site_id": "site-A", "server": "https://example.invalid"})
    for record in value["records"]:
        record["subject_id"] = "view:v1"
    return value


def query_payload():
    value = v2_payload()
    value["query_authorized"] = True
    source = value["sources"][0]
    value["query_authorizations"] = [{"id": "approval-1", "target": copy.deepcopy(source["target"]), "fields": ["field-1"],
        "filters": ["Region=East"], "purpose": "requested category example", "approval_ref": "fixture:user-request", "row_limit": 10}]
    source.update(type="queried_data", authorization_id="approval-1", query={"fields": ["field-1"], "filters": ["Region=East"],
        "grain": "category", "aggregation": "distinct", "row_limit": 5, "returned_rows": 2})
    return value


class EvidenceTests(unittest.TestCase):
    def test_reference_example_is_valid(self):
        reference = SCRIPT.parent/'evidence-contract.md'
        example = re.search(r'```json\n(.*?)\n```', reference.read_text(encoding='utf-8'), re.S).group(1)
        result = self.run_cli(json.loads(example))
        self.assertEqual(result.returncode, 0, result.stderr)

    def run_cli(self, payload, cwd=None):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(payload, handle)
            path = Path(handle.name)
        try:
            return subprocess.run([sys.executable, str(SCRIPT.resolve()), str(path.resolve())], cwd=cwd, capture_output=True, text=True, check=False)
        finally:
            path.unlink()

    def test_valid_ledger_and_counts(self):
        output = json.loads(self.run_cli(valid_payload()).stdout)
        self.assertEqual(output["summary"]["records_by_status"], {"conflicted": 0, "inferred": 1, "observed": 1, "unknown": 1})
        self.assertEqual(output["summary"]["sources_by_type"], {"view_image": 1})

    def test_cross_directory_cli(self):
        self.assertEqual(self.run_cli(valid_payload(), cwd=tempfile.gettempdir()).returncode, 0)

    def test_queried_data_requires_authorization(self):
        payload = valid_payload()
        payload["sources"][0]["type"] = "queried_data"
        self.assertEqual(self.run_cli(payload).returncode, 2)
        payload["query_authorized"] = True
        self.assertEqual(self.run_cli(payload).returncode, 0)

    def test_observed_requires_source(self):
        payload = valid_payload()
        payload["records"][0]["sources"] = []
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_inferred_requires_note(self):
        payload = valid_payload()
        del payload["records"][1]["note"]
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_unknown_requires_null_and_no_sources(self):
        payload = valid_payload()
        payload["records"][2]["value"] = "daily"
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_rejects_duplicate_claim_case_insensitively(self):
        payload = valid_payload()
        payload["records"].append({"id": "r4", "subject": "Dashboard", "attribute": "Title", "value": "Other", "status": "observed", "sources": ["img"]})
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_rejects_unknown_source_reference(self):
        payload = valid_payload()
        payload["records"][0]["sources"] = ["missing"]
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_rejects_unreferenced_source(self):
        payload = valid_payload()
        payload["sources"].append({"id": "meta", "type": "view_metadata", "scope": "metadata"})
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_rejects_unknown_top_level_key(self):
        payload = valid_payload()
        payload["publish"] = True
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_allows_unresolved_target_id(self):
        payload = valid_payload()
        payload["target"]["id"] = None
        self.assertEqual(self.run_cli(payload).returncode, 0)

    def test_rejects_nested_value_objects(self):
        payload = valid_payload()
        payload["records"][0]["value"] = {"unsafe": "shape"}
        self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_malformed_enum_types_return_clean_errors(self):
        for path in (("artifact_type",), ("target", "kind"), ("sources", 0, "type"), ("records", 0, "status"), ("schema_version",)):
            for bad in ([], {}, None, 1):
                with self.subTest(path=path, bad=bad):
                    payload = valid_payload()
                    node = payload
                    for part in path[:-1]:
                        node = node[part]
                    node[path[-1]] = bad
                    result = self.run_cli(payload)
                    self.assertEqual(result.returncode, 2)
                    self.assertFalse(json.loads(result.stderr)["ok"])
                    self.assertNotIn("Traceback", result.stderr)

    def test_nonfinite_numbers_rejected_nested_or_scalar(self):
        for number in (float('nan'), float('inf'), float('-inf')):
            for value in (number, [number]):
                payload = valid_payload()
                payload['records'][0]['value'] = value
                with self.assertRaises(ValueError):
                    validate(payload)
                self.assertEqual(self.run_cli(payload).returncode, 2)

    def test_strict_json_and_encoding_errors(self):
        for content in (b'{"x":1,"x":2}', b'\xff\xfe\xff', b'{broken', b'{"value":NaN}'):
            with self.subTest(content=content), tempfile.TemporaryDirectory() as directory:
                source = Path(directory)/'bad.json'
                source.write_bytes(content)
                result = subprocess.run([sys.executable, str(SCRIPT), str(source)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(json.loads(result.stderr)['ok'])
                self.assertNotIn('Traceback', result.stderr)

    def test_utf8_bom_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/'ledger.json'
            source.write_text(json.dumps(v2_payload()), encoding='utf-8-sig')
            result = subprocess.run([sys.executable, str(SCRIPT), str(source), '--require-complete'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_legacy_never_claims_complete(self):
        self.assertEqual(validate(valid_payload())['summary']['completion_status'], 'legacy_unassessed')

    def test_empty_ledger_is_no_evidence(self):
        value = v2_payload()
        value.update(sources=[], records=[], coverage={'inventory_complete':True, 'expected_count':0, 'items':[]})
        self.assertEqual(validate(value)['summary']['completion_status'], 'no_evidence')

    def test_current_ledger_reconciles_coverage(self):
        result = validate(v2_payload())
        self.assertEqual(result['summary']['completion_status'], 'complete')
        self.assertEqual(result['summary']['coverage'], {'expected':1,'inventoried':1,'documented':1,'excluded':0,'unresolved':0})
        self.assertFalse(result['summary']['semantic_support_checked'])

    def test_incomplete_inventory_is_partial(self):
        value = v2_payload()
        value['coverage'].update(expected_count=120, inventory_complete=False)
        self.assertEqual(validate(value)['summary']['completion_status'], 'partial')

    def test_complete_inventory_requires_matching_counts(self):
        value = v2_payload()
        value['coverage']['expected_count'] = 2
        with self.assertRaises(ValueError):
            validate(value)

    def test_documented_item_requires_records(self):
        value = v2_payload()
        value['coverage']['items'].append({'id':'missing','label':'Missing','disposition':'documented','identity_status':'resolved'})
        value['coverage']['expected_count'] = 2
        with self.assertRaises(ValueError):
            validate(value)

    def test_same_caption_different_field_ids_allowed(self):
        value = v2_payload()
        value['records'].append({'id':'r4','subject_id':'table2:status','subject':'dashboard','attribute':'title','value':'Other','status':'observed','sources':['img']})
        value['coverage']['items'].append({'id':'table2:status','label':'Sales','disposition':'documented','identity_status':'resolved'})
        value['coverage']['expected_count'] = 2
        self.assertEqual(validate(value)['summary']['completion_status'], 'complete')

    def test_duplicate_subject_id_claim_rejected_despite_caption_change(self):
        value = v2_payload()
        duplicate = copy.deepcopy(value['records'][0])
        duplicate.update(id='r4', subject='Renamed caption')
        value['records'].append(duplicate)
        with self.assertRaises(ValueError):
            validate(value)

    def test_source_provenance_is_required_in_v2(self):
        for key in ('locator','retrieved_at','target'):
            value = v2_payload()
            del value['sources'][0][key]
            with self.assertRaises(ValueError):
                validate(value)

    def test_timestamp_requires_timezone(self):
        for bad in ('2026-12-07', '2026-12-07T12:00:00', 'yesterday', []):
            value = v2_payload()
            value['sources'][0]['retrieved_at'] = bad
            with self.assertRaises(ValueError):
                validate(value)

    def test_unresolved_identity_remains_partial(self):
        for node in ('primary','source'):
            value = v2_payload()
            target = value['target'] if node == 'primary' else value['sources'][0]['target']
            target['site_id'] = None
            self.assertEqual(validate(value)['summary']['completion_status'], 'partial')

    def test_query_matches_authorized_scope(self):
        self.assertEqual(validate(query_payload())['summary']['completion_status'], 'complete')

    def test_query_scope_mismatches_rejected(self):
        for key, bad in (('fields',['extra-field']),('filters',['Region=West']),('row_limit',11),('returned_rows',6)):
            value = query_payload()
            value['sources'][0]['query'][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(value)
        value = query_payload()
        value['sources'][0]['target']['site_id'] = 'site-B'
        with self.assertRaises(ValueError):
            validate(value)

    def test_query_missing_approval_rejected(self):
        value = query_payload()
        value['query_authorizations'] = []
        with self.assertRaises(ValueError):
            validate(value)

    def test_conflict_retains_both_sources_and_is_partial(self):
        value = v2_payload()
        other = copy.deepcopy(value['sources'][0])
        other.update(id='other', locator='fixture:other')
        value['sources'].append(other)
        value['records'][0].update(status='conflicted', value=None, sources=['img','other'], note='Titles disagree')
        result = validate(value)
        self.assertEqual(result['summary']['completion_status'], 'partial')
        self.assertEqual(result['summary']['records_by_status']['conflicted'], 1)

    def test_conflict_cannot_hide_a_canonical_value(self):
        value = v2_payload()
        value['records'][0].update(status='conflicted', note='Conflict')
        with self.assertRaises(ValueError):
            validate(value)

    def test_exclusions_require_reason_and_no_records(self):
        value = v2_payload()
        item = {'id':'excluded','label':'Outside requested subset','disposition':'excluded','identity_status':'resolved'}
        value['coverage']['items'].append(item)
        value['coverage']['expected_count'] = 2
        with self.assertRaises(ValueError):
            validate(value)
        item['reason'] = 'User requested only measures'
        self.assertEqual(validate(value)['summary']['coverage']['excluded'], 1)
        value['records'][0]['subject_id'] = 'excluded'
        with self.assertRaises(ValueError):
            validate(value)

    def test_unresolved_item_is_partial(self):
        value = v2_payload()
        value['coverage']['items'][0].update(disposition='unresolved', reason='Metadata inaccessible')
        self.assertEqual(validate(value)['summary']['completion_status'], 'partial')

    def test_output_is_revalidatable_and_summary_cannot_be_forged(self):
        for payload in (valid_payload(),v2_payload(),query_payload()):
            result = validate(payload)
            self.assertEqual(validate(result), result)
            result['summary']['completion_status']='fake-complete'
            self.assertNotEqual(validate(result)['summary']['completion_status'], 'fake-complete')

    def test_complete_flag_distinguishes_valid_partial(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'ledger.json'
            path.write_text(json.dumps(valid_payload()), encoding='utf-8')
            result = subprocess.run([sys.executable,str(SCRIPT),str(path),'--require-complete'],capture_output=True,text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)['summary']['completion_status'], 'legacy_unassessed')

    def test_local_subject_identity_blocks_completion(self):
        value = v2_payload()
        value['coverage']['items'][0]['identity_status'] = 'local'
        result = validate(value)
        self.assertEqual(result['summary']['completion_status'], 'partial')
        self.assertEqual(result['summary']['local_subject_identity'], ['view:v1'])

    def test_v2_requires_subject_identity_status(self):
        value = v2_payload()
        del value['coverage']['items'][0]['identity_status']
        with self.assertRaises(ValueError):
            validate(value)

    def test_agreed_dashboard_section_is_not_unresolved_field_identity(self):
        value = v2_payload()
        value['coverage']['items'][0]['identity_status'] = 'section'
        self.assertEqual(validate(value)['summary']['completion_status'], 'complete')
        value['artifact_type'] = 'datasource_dictionary'
        with self.assertRaises(ValueError):
            validate(value)

    def empty_inventory(self, outcome="success"):
        value = v2_payload()
        value["artifact_type"] = "datasource_dictionary"
        value["target"]["kind"] = "datasource"
        source = value["sources"][0]
        source.update(id="m", type="datasource_metadata", scope="Requested field family")
        source["target"]["kind"] = "datasource"
        value["records"] = []
        value["coverage"] = {
            "inventory_complete": outcome == "success",
            "expected_count": 0 if outcome == "success" else None,
            "items": [],
            "receipt": {"outcome": outcome, "source_id": "m"},
        }
        return value

    def test_successful_empty_inventory_retains_its_receipt(self):
        result = validate(self.empty_inventory())
        self.assertEqual(result["summary"]["completion_status"], "complete")
        self.assertEqual(result["summary"]["coverage"]["documented"], 0)
        self.assertEqual(result["summary"]["coverage"]["expected"], 0)
        self.assertEqual(result["coverage"]["receipt"], {"outcome": "success", "source_id": "m"})
        self.assertEqual(result["sources"][0]["id"], "m")
        self.assertEqual(validate(result), result)

    def test_denied_and_unknown_receipts_require_partial_inventory(self):
        for outcome in ("denied", "unknown"):
            with self.subTest(outcome=outcome):
                value = self.empty_inventory(outcome)
                result = validate(value)
                self.assertEqual(result["summary"]["completion_status"], "partial")
                self.assertIsNone(result["summary"]["coverage"]["expected"])
                value["coverage"].update(inventory_complete=True, expected_count=0)
                with self.assertRaises(ValueError):
                    validate(value)

    def test_empty_inventory_receipt_requires_matching_metadata(self):
        for problem in ("wrong_site", "wrong_object", "missing_source", "view_image"):
            with self.subTest(problem=problem):
                value = self.empty_inventory()
                source = value["sources"][0]
                if problem == "wrong_site":
                    source["target"]["site_id"] = "site-B"
                elif problem == "wrong_object":
                    source["target"]["id"] = "another-datasource"
                elif problem == "missing_source":
                    value["coverage"]["receipt"]["source_id"] = "missing"
                else:
                    source["type"] = "view_image"
                with self.assertRaises(ValueError):
                    validate(value)

    def dependency_ledger(self, attribute, names, status="observed"):
        value = v2_payload()
        value["artifact_type"] = "datasource_dictionary"
        value["target"]["kind"] = "datasource"
        value["sources"][0]["type"] = "datasource_metadata"
        value["sources"][0]["target"]["kind"] = "datasource"
        record = value["records"][0]
        record.update(attribute=attribute, value=names, status=status)
        if status == "inferred":
            record["note"] = "Input order inferred from the supplied formula."
        value["records"] = [record]
        return value

    def test_dependency_lists_retain_order_at_twenty_and_twenty_one(self):
        for size in (20, 21):
            names = [f"field-{i:02d}" for i in reversed(range(size))]
            for attribute in ("inputs", "dependencies"):
                for status in ("observed", "inferred"):
                    with self.subTest(size=size, attribute=attribute, status=status):
                        result = validate(self.dependency_ledger(attribute, names, status))
                        self.assertEqual(result["summary"]["completion_status"], "complete")
                        self.assertEqual(result["records"][0]["value"], names)
                        self.assertEqual(validate(json.loads(json.dumps(result))), result)

    def test_dashboard_can_document_a_calculation_dependency_list(self):
        value = v2_payload()
        names = [f"field-{i:02d}" for i in reversed(range(21))]
        value["records"][0].update(attribute="dependencies", value=names)
        result = validate(value)
        self.assertEqual(result["records"][0]["value"], names)
        self.assertEqual(result["summary"]["completion_status"], "complete")

    def test_long_list_extension_is_limited_to_dependency_strings(self):
        names = [f"field-{i}" for i in range(21)]
        for attribute, values in (("sample values", names), ("inputs", names[:-1] + [" "]),
                                  ("dependencies", names[:-1] + [4]), ("inputs", names[:-1] + [["child"]])):
            with self.subTest(attribute=attribute, last=values[-1]):
                with self.assertRaises(ValueError):
                    validate(self.dependency_ledger(attribute, values))

    def test_long_list_does_not_enable_duplicate_dependency_claims(self):
        value = self.dependency_ledger("inputs", [f"field-{i}" for i in range(21)])
        second = copy.deepcopy(value["records"][0])
        second.update(id="r-next", value=["field-21"])
        value["records"].append(second)
        with self.assertRaises(ValueError):
            validate(value)

    def test_wide_dictionary_preserves_all_field_ids(self):
        value = v2_payload()
        value['artifact_type'] = 'datasource_dictionary'
        value['target']['kind'] = 'datasource'
        value['sources'][0].update(type='datasource_metadata')
        value['sources'][0]['target']['kind'] = 'datasource'
        value['records'] = [{'id':f'r{i}', 'subject_id':f'ds:field{i}', 'subject':'Status', 'attribute':'type',
                            'value':'string', 'status':'observed', 'sources':['img']} for i in range(5000)]
        value['coverage'] = {'inventory_complete':True, 'expected_count':5000,
            'items':[{'id':f'ds:field{i}','label':'Status','disposition':'documented','identity_status':'resolved'} for i in range(5000)]}
        result = validate(value)
        self.assertEqual(result['summary']['coverage']['documented'], 5000)
        self.assertEqual(len(result['records']), 5000)
        self.assertEqual(result['summary']['completion_status'], 'complete')


if __name__ == "__main__":
    unittest.main()
