import unittest
from scripts.week5_source1_02a1 import build, classify
from scripts.week5_source1_02a import extract_strict_partial
class TriageTest(unittest.TestCase):
 def test_coverage_selection(self):
  rows, chosen=build(); self.assertEqual(len(rows),574); self.assertEqual(len(chosen),50); self.assertEqual(len({r['clause_id'] for r,_ in chosen}),50)
  self.assertEqual([g for _,g in chosen].count('rename'),2); self.assertEqual([g for _,g in chosen].count('partial_or_remainder'),20); self.assertEqual([g for _,g in chosen].count('complex_or_extraction'),18); self.assertEqual([g for _,g in chosen].count('large_city'),10)
  self.assertEqual([r['clause_id'] for r,_ in chosen],[r['clause_id'] for r,_ in build()[1]])
 def test_overlapping_scope(self):
  labels,_=classify('Sắp xếp toàn bộ diện tích tự nhiên của xã A, một phần diện tích tự nhiên của xã B và phần còn lại của xã C thành xã D','xã D')
  self.assertTrue({'B','C','E'} <= set(labels))
 def test_rename_no_fact(self):
  labels,_=classify('Đổi tên xã A thành xã B.');self.assertIn('D',labels);self.assertIsNone(extract_strict_partial('Đổi tên xã A thành xã B.'))
 def test_strict_parser_refuses_multiple_partial(self):
  self.assertIsNone(extract_strict_partial('Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã A và một phần diện tích tự nhiên, quy mô dân số của xã B và xã C thành xã mới'))
if __name__=='__main__':unittest.main()
