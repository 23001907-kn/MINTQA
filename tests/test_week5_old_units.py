import csv
import subprocess
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class OldUnitExtractionTests(unittest.TestCase):
 def test_context_mixed_types_and_malformed_text(self):
  for script in ('week5_extract_clauses.py','week5_extract_old_units.py','week5_audit_old_units.py'):
   subprocess.run([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,check=True,capture_output=True)
  with (ROOT/'data/week5/work/source1_origin_candidates.csv').open(encoding='utf-8-sig',newline='') as f:
   rows=list(csv.DictReader(f))
  def objects(prefix): return [r['object'].split(' (trước sắp xếp;')[0] for r in rows if r['fact_id'].startswith(prefix)]
  self.assertEqual(objects('S1-1654-006-'),['xã Tân An','xã Tân Thạnh (thị xã Tân Châu)','xã Long An'])
  self.assertEqual(objects('S1-1654-009-'),['thị trấn Phú Mỹ','xã Tân Hòa (huyện Phú Tân)','xã Tân Trung','xã Phú Hưng'])
  self.assertEqual(objects('S1-1683-004-'),[])
  self.assertTrue(all(r['check_result']=='not_checked' for r in rows))
if __name__=='__main__': unittest.main()
