import json,pathlib,hashlib,collections,datetime
P=pathlib.Path(__file__).resolve().parent;W=P.parents[1]; old=[json.loads(x) for x in (W/'work/task2_c4_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];new=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
assert len(old)==len(new)==77
assert [(r['source_id'],r['fact_id']) for r in old]==[(r['source_id'],r['fact_id']) for r in new]
changes=[(a,b) for a,b in zip(old,new) if a['verdict']!=b['verdict']]
assert len(changes)==2 and {b['source_id'] for a,b in changes}=={'2','5'} and {b['fact_id'] for a,b in changes}=={'S2-03A-UPD-CAOBANG-CHUTICH'}
for a,b in changes:
 assert b['verdict']=='PASS' and all(c['status'] in ('PASS','N/A') for c in b['conditions'].values())
 assert b['conditions']['C4']['evidence']['is_wikidata_qid'] is False
for r in new:
 if r['conditions']['C2']['status']=='UNKNOWN':
  h=(r['conditions']['C2'].get('evidence') or {}).get('batch_history')
  if h: assert h['timestamp'] <= '2024-12-31T16:59:59Z' and h['qid_identity_verified'] is False
s=P/'delivery_stage'; facts=[json.loads(x) for x in (s/'candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
hit=[x for x in facts if x['fact_id']=='S2-03A-UPD-CAOBANG-CHUTICH'];assert len(hit)==1 and hit[0]['source_id']=='2|5' and hit[0]['check_result']=='PASS'
assert len(facts)==12065 and all(len(x)==20 for x in facts)
assert hashlib.sha256((s/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((W/'delivery_current/popularity_results.jsonl').read_bytes()).digest()
print('PASS: sample invariance, 2 provenance visits/1 fact, conditions, revision cutoff, 20 fields, popularity unchanged')
