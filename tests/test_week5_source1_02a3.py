from scripts.week5_source1_02a import extract_whole_and_remainder

def test_whole_plus_remainder():
 q='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã An A và phần còn lại của xã An B sau khi sắp xếp theo quy định tại khoản 9, khoản 10 Điều này thành xã mới có tên gọi là xã An C.'
 assert extract_whole_and_remainder(q)==[('xã An A','toàn bộ diện tích tự nhiên và quy mô dân số'),('xã An B','phần còn lại sau khoản 9, khoản 10')]

def test_refuses_multiple_units_and_partial():
 q='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã An A và phần còn lại của xã An B sau khi sắp xếp theo quy định tại khoản 9 Điều này thành xã mới có tên gọi là xã An C.'
 assert extract_whole_and_remainder(q.replace('xã An A và','xã An A, xã An D và')) is None
 assert extract_whole_and_remainder(q.replace('phần còn lại','một phần')) is None
import json
from pathlib import Path
from src.week5_pipeline import REQUIRED

def test_batch_output_coverage_and_provenance():
 root=Path(__file__).resolve().parents[1]/'data/week5/runs'
 def load(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
 old=load(root/'prompt02a1_20261208/batch50_review.jsonl');prev=load(root/'prompt02a2_20261208/batch12_review.jsonl'); now=load(root/'prompt02a3_20261208/batch36_review.jsonl');facts=load(root/'prompt02a3_20261208/new_facts.jsonl')
 expected={x['clause_id'] for x in old}-{x['clause_id'] for x in prev}-{'1660-1-096','1671-1-120'}
 assert len(expected)==36 and {x['clause_id'] for x in now}==expected
 assert len(facts)==len({x['fact_id'] for x in facts})
 assert {i for x in now for i in x['fact_ids']}=={x['fact_id'] for x in facts}
 for f in facts:
  assert set(REQUIRED)<=set(f) and f['label_status']=='provisional' and f['check_result']=='not_checked'
  assert f['provenance'][0]['pdf_page'] and f['provenance'][0]['contribution_scope'] and f['quote']

def test_scope_for_area_and_population_only():
 p=Path(__file__).resolve().parents[1]/'data/week5/runs/prompt02a3_20261208/new_facts.jsonl'
 f=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
 by={x['fact_id']:x['provenance'][0]['contribution_scope'] for x in f}
 assert by['S1-1665-062-02a3-03']=='toàn bộ diện tích tự nhiên'
 assert by['S1-1665-064-02a3-04']=='phần quy mô dân số còn lại sau khoản 63'
