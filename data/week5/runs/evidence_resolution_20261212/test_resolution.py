import collections,json,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parent;BASE=pathlib.Path('data/week5/runs/week5_completion_20261212')
def rows(path):
 with path.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def test_locked_sample_attributions():
 old=rows(BASE/'sample_verification_final.jsonl');new=rows(P/'sample_reviews_updated.jsonl')
 assert [(r['source_id'],r['fact_id']) for r in old]==[(r['source_id'],r['fact_id']) for r in new]
 assert len(new)==77
def test_verdicts_have_adequate_conditions():
 for r in rows(P/'sample_reviews_updated.jsonl'):
  c=[x['status'] for x in r['conditions'].values()]
  if r['verdict']=='PASS':assert all(x in ('PASS','N/A') for x in c)
  if r['verdict']=='UNVERIFIED':assert 'UNKNOWN' in c and 'FAIL' not in c
  if r['verdict']=='FAIL':assert 'FAIL' in c
def test_f1_historical_claims_distinguish_schedule():
 x=rows(P/'wikidata_history_evidence.jsonl')[0];c=x['claims']
 assert x['revision_id']==2281058729 and 'P276' not in c
 assert c['P582'][0]['mainsnak']['datavalue']['value']['time'].startswith('+2025-04-06')
 assert x['date_result'].endswith('unresolved')
def test_identity_new_old_distinct():
 z=json.loads((P/'temporary_entity_registry.json').read_text(encoding='utf8'))
 assert len({x['id'] for x in z})==len(z)==7
 assert not any(x['is_wikidata_qid'] for x in z)
 assert z[0]['id']!=z[1]['id'] and 'Long Tuyền' in z[0]['name'] and 'Long Tuyền' in z[1]['name']
def test_updated_facts_4_and_identity_preserved():
 z=rows(P/'updated_fact_verification.jsonl')
 assert len(z)==4 and len({x['fact_id'] for x in z})==4
 assert next(x for x in z if x['fact_id']=='S2-03A-UPD-QUANGNINH-CHUTICH')['status']=='PASS'
 assert len(next(x for x in z if x['fact_id']=='S2-03A-UPD-CAOBANG-CHUTICH')['sample_attributions'])==2
def test_changes_2_and_no_double_count():
 z=rows(P/'verdict_changes.jsonl');assert len(z)==2 and all(x['old_verdict']=='UNVERIFIED' and x['new_verdict']=='PASS' for x in z)
def test_checkpoint_contains_complete_records_and_same_input():
 z=rows(P/'committed_reviews.jsonl');c=json.loads((P/'checkpoint.json').read_text(encoding='utf8'))
 assert c['completed_records']==len(z)==77 and c['input_sha256']==hashlib.sha256((BASE/'sample_verification_final.jsonl').read_bytes()).hexdigest()
def test_other_unverified_not_false_failure():
 assert all(x['verdict']!='FAIL' for x in rows(P/'sample_reviews_updated.jsonl'))
