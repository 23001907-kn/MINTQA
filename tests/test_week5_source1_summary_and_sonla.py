import json,pathlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
def test_ten_summaries_account_for_each_typed_created_unit_without_claiming_full_coverage():
 rows=read('summary_10_count_reconciliation.jsonl')
 assert len(rows)==10
 for r in rows:
  assert r['status']=='COUNT_ACCOUNTED' and not r['unknown_clauses']
  assert r['declared_total']==r['creation_clauses']==r['distinct_typed_names']
 assert sum(r['special_districts'] for r in rows)==3

def test_sonla_candidates_keep_old_new_evidence_and_unverified():
 rows=read('source1_sonla_parent_candidates.jsonl');assert len(rows)==3
 assert len({x['fact_id'] for x in rows})==3
 for r in rows:
  assert r['label']=='Updated' and r['old_value'].startswith('huyện ')
  assert r['object']=='tỉnh Sơn La' and r['check_result']=='UNVERIFIED'
  assert r['in_sample'] is False and r['subject_qid'] is None and r['object_qid'] is None
  assert any(x['source']=='old_parent_context' for x in r['provenance'])
  assert any(x['source']=='new_local_context' for x in r['provenance'])