import collections,hashlib,importlib.util,json,pathlib
P=pathlib.Path('data/week5/final_review_20261211');S=pathlib.Path('data/week5/submission_qa_20261211')
def rows(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def test_ids_and_date_correction():
 a=rows(S/'candidate_facts.jsonl');b=rows(P/'candidate_facts.jsonl');assert {x['fact_id'] for x in a}=={x['fact_id'] for x in b}
 changes=json.loads((P/'date_change_log.json').read_text(encoding='utf8'));assert len(changes)==52
 old={x['fact_id']:x for x in a};new={x['fact_id']:x for x in b}
 for c in changes:
  assert old[c['fact_id']]['effective_date']==c['old'] and new[c['fact_id']]['effective_date'] is None
  assert new[c['fact_id']]['effective_date_basis']['kind']=='legal_effective_date'
def test_all_review_conditions_and_no_verdict_change():
 reviews=rows(P/'sample_reviews.jsonl');assert len(reviews)==sum(len(x['checks_by_source']) for x in rows(P/'candidate_facts.jsonl'))
 for x in reviews:
  assert set(x['conditions'])=={'C1','C2','C3','C4','C5'} and x['verdict']==x['source_verdict_record']['verdict']
def test_popularity_fixed_and_pdf_checked():
 assert hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).hexdigest()==hashlib.sha256((S/'popularity_results.jsonl').read_bytes()).hexdigest()
 z=json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'));assert z['page_count']==4 and z['match'] and z['lines_checked']>8
def test_source_date_group_coverage():
 groups=json.loads((P/'source1_relation_date_groups.json').read_text(encoding='utf8'));facts=rows(P/'candidate_facts.jsonl');actual={x['fact_id'] for x in facts if '1' in x['source_ids']};ids=[fid for g in groups for fid in g['fact_ids']];assert set(ids)==actual and len(ids)==len(actual)
def test_median_and_wilson_missing():
 spec=importlib.util.spec_from_file_location('review_summary',P/'summary.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);z=m.calculate();assert all(x['wilson95'] is None and x['projected_yield'] is None for x in z['rows']);assert z['popularity']['coverage']['F_R']==0 and z['popularity']['coverage']['fact_pop_near_T1']==0
 assert z['raw_attribution']-z['unique_source_attribution']==z['confirmed_removed_source1_duplicates']