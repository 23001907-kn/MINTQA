import pathlib,json,hashlib,collections
p=pathlib.Path('data/week5/work/task2_closure_round2_20261213');w=pathlib.Path('data/week5'); old=[json.loads(x) for x in (w/'work/task2_verdict_closure_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];new=[json.loads(x) for x in (p/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
assert len(new)==len(old)==77
assert [(x['source_id'],x['fact_id']) for x in new]==[(x['source_id'],x['fact_id']) for x in old]
changes=[(a,b) for a,b in zip(old,new) if a['verdict']!=b['verdict']]
assert {b['fact_id'] for a,b in changes}=={'S5-06A-UPD-QUANGNINH-BITHU','s4-05b-foreign-001'} and all(b['verdict']=='PASS' and all(c['status'] in ('PASS','N/A') for c in b['conditions'].values()) for a,b in changes)
assert sum(x['fact_id']=='S2-03A-UPD-CAOBANG-CHUTICH' and x['verdict']=='PASS' for x in new)==2
for r in new:
 h=(r['conditions']['C2'].get('evidence') or {}).get('batch_history_round2')
 if h:assert h['timestamp']<='2024-12-31T16:59:59Z' and h['qid_identity_verified'] is False and r['conditions']['C2']['status']=='UNKNOWN'
facts=[json.loads(x) for x in (p/'delivery_stage/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
assert len(facts)==12065 and all(len(x)==20 for x in facts)
for fid in ('S5-06A-UPD-QUANGNINH-BITHU','s4-05b-foreign-001'):
 assert len([x for x in facts if x['fact_id']==fid and x['check_result']=='PASS' and x['in_sample'] is False])==1
m=next(x for x in facts if x['fact_id']=='s4-05b-foreign-001'); assert m['intermediate_values'][0]['not_official_minister'] is True
assert hashlib.sha256((p/'delivery_stage/popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((w/'delivery_current/popularity_results.jsonl').read_bytes()).digest()
print('PASS sample continuity, verdict evidence, Wikidata T1, acting minister, candidate schema, unchanged popularity')
