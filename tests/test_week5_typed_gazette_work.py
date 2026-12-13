import json,pathlib,collections
from scripts.week5_source1_parser_experimental import parse,norm
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
def test_mixed_typed_candidates_are_linked_to_unmodified_gazette_clause():
 rows=read('typed_gazette_candidate_stage.jsonl');g={(x['resolution'],x['clause']):x for x in read('gazette_clause_comparison_v3.jsonl') if x['status']!='EXTRA_OFFICIAL_CLAUSE'}
 assert len(rows)==121 and len({x['fact_id'] for x in rows})==len(rows)
 for r in rows:
  p=r['provenance'][0];x=g[(p['resolution'],p['clause'])]
  assert norm(r['quote'])==norm(x['official_clause_text'])
  assert r['object'].split(' (trước sắp xếp;')[0].casefold() in {z['object'].casefold() for z in parse(r['quote'])}
  assert r['check_result']=='UNVERIFIED' and r['effective_date']=='2025-07-01' and r['passed_date']=='2025-06-16'
  assert r['subject_qid'] is None and r['object_qid'] is None and r['in_sample'] is False

def test_fact_date_and_resolution_date_remain_separate():
 rows=read('working_candidate_facts.jsonl');r=[x for x in rows if x.get('fact_date_provenance')]
 assert len(r)==296
 assert all(x['effective_date'] is None and x['fact_date_provenance']['document_effective_date']=='2025-06-16' and x['check_result']=='UNVERIFIED' for x in r)

def test_all_legacy_flags_have_a_nonfinal_reconciliation_status():
 rows=read('legacy_1622_reconciled_current.jsonl');assert len(rows)==1622
 assert collections.Counter(x['status'] for x in rows)=={'TEXT_MATCH_IN_CURRENT_CLAUSE_IDENTITY_PENDING':265,'QUALIFIER_DIFFERENCE_IDENTITY_PENDING':2,'NO_MATCH_IN_LINKED_CLAUSE_REVIEW':1354,'JOINED_FLAG_ALREADY_SPLIT_IDENTITY_PENDING':1}