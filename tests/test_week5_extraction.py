import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'data/week5/work'

class Week5ExtractionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for script in ('week5_extract_clauses.py', 'week5_audit_clauses.py',
                       'week5_parent_candidates.py', 'week5_extract_provinces.py',
                       'week5_province_candidates.py'):
            subprocess.run([sys.executable, str(ROOT / 'scripts' / script)], cwd=ROOT,
                           check=True, capture_output=True)
        with (WORK / 'source1_clauses.csv').open(encoding='utf-8-sig', newline='') as f:
            cls.clauses = {(r['resolution'], r['clause']): r for r in csv.DictReader(f)}

    def test_known_commune_cases_and_rename(self):
        self.assertEqual(self.clauses[('1657', '1')]['subject_candidate'], 'xã Quảng Lâm')
        self.assertEqual(self.clauses[('1669', '10')]['subject_candidate'], 'phường Ngô Quyền')
        self.assertEqual(self.clauses[('1687', '7')]['subject_candidate'], 'xã Phú Quới')
        self.assertEqual(self.clauses[('1660', '96')]['subject_candidate'], '')
        self.assertTrue(self.clauses[('1660', '96')]['quote'].startswith('Đổi tên'))

    def test_audit_and_binary_province_counts(self):
        audit = json.loads((WORK / 'source1_audit.json').read_text(encoding='utf8'))
        self.assertEqual(len(audit), 34)
        self.assertTrue(all(r['numbering_ok'] for r in audit))
        with (WORK / 'source2_origin_candidates.csv').open(encoding='utf-8-sig', newline='') as f:
            candidates = list(csv.DictReader(f))
        self.assertEqual(len(candidates), 52)
        self.assertEqual(len({r['fact_id'] for r in candidates}), 52)
        can_tho = [r for r in candidates if r['fact_id'].startswith('S2-19-')]
        self.assertEqual(len(can_tho), 3)
        self.assertTrue(all(r['effective_date'] == '2025-06-12' and r['operation_date'] == '2025-07-01' for r in can_tho))

if __name__ == '__main__':
    unittest.main()
