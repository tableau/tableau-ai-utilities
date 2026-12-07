import subprocess
import json
import tempfile
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parent / "calc_checks.py"
sys.path.insert(0, str(SCRIPT.parent))

from calc_checks import check_stored_formula, normalize


class CalcChecksTests(unittest.TestCase):
    def test_identifiers_are_preserved_exactly(self):
        for field in ('[Sales  Amount]', '[SUM (USD)]', '[Profit//Loss]', '[A/*B*/]', "[Bob's Sales]"):
            self.assertEqual(normalize(field), field)
        self.assertNotEqual(normalize('[Sales  Amount]'), normalize('[Sales Amount]'))

    def test_block_comments_do_not_merge_tokens_or_change_literals(self):
        self.assertEqual(normalize('SUM(/* note */[A//B])'), 'sum ( [A//B] )')
        self.assertEqual(normalize("'/* literal */' // removed"), "'/* literal */'")
        self.assertEqual(normalize('1/* note */+2'), '1 + 2')

    def test_normalize_preserves_fields_and_folds_functions(self):
        self.assertEqual(normalize("SUM ( [Sales] ) // note\n / COUNT([ID])"), "sum ( [Sales] ) / count ( [ID] )")

    def test_normalize_preserves_comment_markers_and_whitespace_in_strings(self):
        formula = "IF [URL] = 'https://example.test/a  b' THEN SUM ( [Sales] ) END // note"
        self.assertEqual(
            normalize(formula),
            "IF [URL] = 'https://example.test/a  b' THEN sum ( [Sales] ) END",
        )

    def test_check_accepts_expected_operator(self):
        result = check_stored_formula("IF [Sales] < 10 THEN 1 END", ["<"])
        self.assertTrue(result["ok"])

    def test_check_rejects_double_escape_and_missing_operator(self):
        result = check_stored_formula("[Sales] &amp;lt; 10", ["<"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["issues"]), 2)

    def test_cli_returns_nonzero_for_invalid_formula(self):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "check", "--expect-operator", ">"],
            input="",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 1)
        self.assertIn("stored formula is empty", completed.stdout)

    def test_expected_operator_ignores_non_code_spans(self):
        for formula in ("SUM([Sales]) // <", "SUM([Sales]) /* < */", "IF [Sales] > 10 THEN '<' ELSE '' END", "SUM([Sales < Target])"):
            with self.subTest(formula=formula):
                self.assertFalse(check_stored_formula(formula, ["<"])["ok"])

    def test_operator_tokens_are_exact(self):
        self.assertFalse(check_stored_formula('[Sales] <= 10', ['<'])["ok"])
        self.assertTrue(check_stored_formula('[Sales] <= 10', ['<='])["ok"])
        self.assertTrue(check_stored_formula('[A] AND NOT [B]', ['AND', 'NOT'])["ok"])
        self.assertFalse(check_stored_formula('[CANDY]', ['AND'])["ok"])

    def test_literals_and_comments_do_not_cause_transport_false_alarms(self):
        for formula in ("'&amp;lt;'", "'[Parameters].[Parameters].Budget'", "[Label &amp;lt;]", "1 // &amp;lt; [Parameters].[Parameters].", '"http://a/*x*/"'):
            with self.subTest(formula=formula):
                self.assertTrue(check_stored_formula(formula, [])["ok"])

    def test_empty_and_comment_only_formulas_fail(self):
        for formula in ('', ' \t\n', '// ignored', '/* ignored */', '// first\n/* next */'):
            with self.subTest(formula=formula):
                self.assertFalse(check_stored_formula(formula, [])["ok"])

    def test_unclosed_spans_fail(self):
        for formula in ("'unfinished", '"unfinished', '[Sales', '#2025-01-01', '1 /* unfinished'):
            with self.subTest(formula=formula):
                self.assertFalse(check_stored_formula(formula, [])["ok"])
                with self.assertRaises(ValueError):
                    normalize(formula)

    def test_delimiter_balance_excludes_opaque_spans(self):
        for formula in ('SUM([Sales]', '{FIXED [A]: SUM([B])', 'SUM([A]))', '({)}'):
            self.assertFalse(check_stored_formula(formula, [])["ok"])
        self.assertTrue(check_stored_formula("'({'", [])["ok"])

    def test_normalization_ignores_optional_spacing_and_case(self):
        expected = normalize('IF [Sales] > 0 THEN SUM([Sales]) ELSE 0 END')
        for formula in ('if [Sales]>0 then sum ( [Sales] ) else 0 end', 'IF\n[Sales]>0 THEN SUM(/*comment*/[Sales]) ELSE 0 END'):
            self.assertEqual(normalize(formula), expected)

    def test_normalization_preserves_semantic_differences(self):
        for left, right in (("'A  B'", "'A B'"), ('[Sales  Total]', '[Sales Total]'), ('[A]<=[B]', '[A]< = [B]'), ('SUM([A])', 'AVG([A])'), ('1/*x*/2', '12')):
            self.assertNotEqual(normalize(left), normalize(right))

    def test_normalization_idempotent(self):
        for formula in ('SUM([A])/[B]', "IF [URL]='http://a b' THEN #2025-01-01# END", '{FIXED [C]:SUM([S])}', '1e-3 + .25'):
            self.assertEqual(normalize(normalize(formula)), normalize(formula))

    def test_intended_comparison_detects_truncation_and_changed_reference(self):
        expected = 'SUM([Sales]) / COUNT([ID])'
        self.assertTrue(check_stored_formula('sum ( [Sales] )/count([ID])', [], expected)["matches_expected"])
        for stored in ('SUM([Sales])', 'SUM([Profit]) / COUNT([ID])'):
            result = check_stored_formula(stored, [], expected)
            self.assertFalse(result['ok'])
            self.assertFalse(result['matches_expected'])

    def test_bad_expected_formula_does_not_match(self):
        for expected in ('', '// empty', '[unfinished'):
            self.assertFalse(check_stored_formula('[Sales]', [], expected)['ok'])

    def test_date_literals_are_opaque(self):
        formula = '#2025-01-01#'
        self.assertEqual(normalize(formula), formula)
        self.assertTrue(check_stored_formula(formula, [])['ok'])
        self.assertFalse(check_stored_formula(formula, ['-'])['ok'])

    def test_backslash_in_identifier_does_not_swallow_closer(self):
        self.assertTrue(check_stored_formula('[Path\\] + 1', ['+'])['ok'])

    def test_escaped_quotes_are_preserved(self):
        for formula in (r"'Bob\'s // label'", '"A\\\"B"', "'it''s a label'"):
            self.assertEqual(normalize(formula), formula)
            self.assertTrue(check_stored_formula(formula, [])['ok'])

    def test_parameter_qualification_allows_spacing_and_comments(self):
        self.assertFalse(check_stored_formula('[Parameters] . /*x*/ [Parameters] . [Budget]', [])['ok'])
        self.assertTrue(check_stored_formula('[Parameters].[Budget]', [])['ok'])

    def test_entity_transport_variants_fail_in_code(self):
        for entity in ('&lt;', '&amp;lt;', '&amp;amp;lt;', '&GT;'):
            self.assertFalse(check_stored_formula('[Sales] ' + entity + ' 10', [])['ok'])

    def test_carriage_return_comments(self):
        self.assertEqual(normalize('// ignored\rSUM([Sales])'), normalize('SUM([Sales])'))

    def test_scope_never_claims_tableau_validation(self):
        result = check_stored_formula('UNKNOWN_FUNCTION([Sales])', [])
        self.assertEqual(result['scope'], 'lexical_transport_only')
        self.assertIsNone(result['matches_expected'])

    def test_cli_missing_file_returns_structured_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(SCRIPT), 'check', '--file', str(Path(directory)/'absent.txt')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(json.loads(result.stderr)['ok'])
            self.assertNotIn('Traceback', result.stderr)

    def test_cli_expected_file_and_utf8_bom(self):
        with tempfile.TemporaryDirectory() as directory:
            expected = Path(directory)/'intended.txt'
            expected.write_text('SUM([Sales])', encoding='utf-8-sig')
            result = subprocess.run([sys.executable, str(SCRIPT), 'check', '--expected-file', str(expected)], input='sum ( [Sales] )', capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(json.loads(result.stdout)['matches_expected'])

    def test_cli_bad_encoding_returns_structured_error(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/'bad.txt'
            source.write_bytes(b'\xff\xfe\xff')
            result = subprocess.run([sys.executable, str(SCRIPT), 'check', '--file', str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(json.loads(result.stderr)['ok'])


if __name__ == "__main__":
    unittest.main()
