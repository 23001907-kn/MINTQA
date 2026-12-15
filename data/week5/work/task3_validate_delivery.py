import json
from pathlib import Path
P=Path('data/week5')
old=[json.loads(x) for x in (P/'delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
new=[json.loads(x) for x in (P/'work/task3_delivery_stage_20261213/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
assert len(old)==len(new)==1000
assert len({r['fact_id'] for r in new})==1000
assert len({(r['subject_qid'],r['property_id'],r['object_qid']) for r in new})==1000
assert sum(r['property_id'] in ('P17','P27','P495') for r in new)<=200
allowed={'bot_stub','bot_stub_evidence','bot_stub_missing_reason','missing_reasons'}
changed=[]
for a,b in zip(old,new):
 assert a['fact_id']==b['fact_id']
 if a!=b:
  assert {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}<=allowed
  assert a['bot_stub']=='unknown' and b['bot_stub'] in ('true','false')
  e=b['bot_stub_evidence']; assert e['timestamp']<='2024-12-31T16:59:59Z'
  if b['bot_stub']=='false': assert e['conservative_cleaned_length']>=3000
  else: assert e['plaintext_length']<1500 and e['creator']=='Cheers!-bot'
  changed.append(b)
assert len(changed)>0 and len({x['subject_qid'] for x in changed})>0
for q in {x['subject_qid'] for x in new}:
 assert len({x['bot_stub'] for x in new if x['subject_qid']==q})==1
print('PASS: sample 1000, restricted group, reviewed subjects and facts, unchanged metrics and consistent subject statuses')
