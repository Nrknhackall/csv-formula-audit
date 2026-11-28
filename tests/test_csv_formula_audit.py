import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from csv_formula_audit import audit_stream, audit_file
import io

ROOT = Path(__file__).resolve().parents[1]

class CsvFormulaAuditTests(unittest.TestCase):
    def test_detects_all_formula_prefixes_with_locations(self):
        r = audit_stream(io.StringIO('safe,=1+1\n+cmd,-1+2,@SUM(A1)\n'))
        self.assertEqual([(f.record, f.column) for f in r.findings], [(1,2),(2,1),(2,2),(2,3)])

    def test_leading_whitespace_checked(self):
        r = audit_stream(io.StringIO('  =HYPERLINK("x")\n'))
        self.assertEqual(len(r.findings), 1)

    def test_quoted_comma_and_multiline_record_positions(self):
        r = audit_stream(io.StringIO('"first\nsecond",=SUM(A1)\n'))
        self.assertEqual((r.records, r.findings[0].record, r.findings[0].column), (1,1,2))

    def test_negative_numeric_is_reported_as_candidate(self):
        self.assertEqual(audit_stream(io.StringIO('-42\n')).findings[0].code, 'formula_prefix')

    def test_no_cell_values_in_report(self):
        r = audit_stream(io.StringIO('=SECRET-CELL\n'))
        self.assertNotIn('SECRET-CELL', json.dumps(r.__dict__, default=lambda x: x.__dict__))

    def test_empty_file_and_empty_cells(self):
        self.assertEqual(audit_stream(io.StringIO('')).records, 0)
        self.assertEqual(audit_stream(io.StringIO(',\n')).findings, [])

    def test_utf8_bom_and_source_unchanged(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'data.csv'; raw = b'\xef\xbb\xbfname,value\r\nAlice,=1+1\r\n'
            p.write_bytes(raw); self.assertEqual(len(audit_file(p).findings), 1); self.assertEqual(p.read_bytes(), raw)

    def test_malformed_csv_reported(self):
        r = audit_stream(io.StringIO('"unclosed\n'))
        self.assertEqual(r.issue, 'invalid_csv')

    def test_cli_exit_codes_and_privacy(self):
        with tempfile.TemporaryDirectory() as td:
            good = Path(td) / 'good.csv'; bad = Path(td) / 'bad.csv'
            good.write_text('a,b\n1,2\n', encoding='utf-8')
            bad.write_text('=CLI-PRIVATE\n', encoding='utf-8')
            g = subprocess.run([sys.executable, str(ROOT / 'csv_formula_audit.py'), str(good)], capture_output=True, text=True, errors='replace')
            b = subprocess.run([sys.executable, str(ROOT / 'csv_formula_audit.py'), str(bad)], capture_output=True, text=True, errors='replace')
            self.assertEqual((g.returncode, b.returncode), (0, 1))
            self.assertNotIn('CLI-PRIVATE', b.stdout)

if __name__ == '__main__':
    unittest.main()
