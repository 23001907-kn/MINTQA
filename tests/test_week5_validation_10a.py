import hashlib,json,pathlib,random
from src.week5_pipeline import REQUIRED, Fact
P=pathlib.Path('data/week5/runs/prompt10a_20261209')
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
def test_800_and_zero_keys():
 x=read(pathlib.Path('data/week5/runs/prompt09b_20261209/screening.jsonl')); assert len(x)==len({r['logid'] for r in x})==800
 assert len({r['pageid'] for r in x if r['pageid']>0})==636 and sum(r['pageid']==0 for r in x)==158
 keys=[('pageid',r['pageid']) if r['pageid']>0 else ('temporary_logid',r['logid']) for r in x]; assert len({k for k in keys if k[0]=='temporary_logid'})==158
def test_replay_locked_selection():
 for n in ['selected_corrected.jsonl','selection_comparison.json','universe_6.jsonl','universe_7.jsonl','sample_6.jsonl','sample_7.jsonl','verdicts.jsonl','combined_statistics.json']:
  assert (P/n).read_bytes()==(P/'replay'/n).read_bytes()
 m=json.loads((P/'manifest.json').read_text(encoding='utf8')); assert all(hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h for p,h in m['input_sha256'].items())
def test_bias_selection_and_no_new_research():
 c=json.loads((P/'selection_comparison.json').read_text(encoding='utf8')); assert c['retained']==13 and c['added']==2 and c['removed']==2 and c['selection_bias_unresolved']
 assert all(z['pageid']==0 for z in c['zero_pageid_newly_selected'])
def test_universe_and_sampling():
 for s in '67':
  u=read(P/f'universe_{s}.jsonl');sample=read(P/f'sample_{s}.jsonl'); assert len(u)==int(s)-5 and len(sample)==len(u)
  assert [z['fact_id'] for z in sample]==sorted(z['fact_id'] for z in random.Random(20261204).sample(u,len(u)))
  for z in u: assert set(z['fact'])==set(REQUIRED) and z['fact']['source_id']==s
def test_conditions_and_literal():
 v=read(P/'verdicts.jsonl'); assert len(v)==3
 for z in v:
  assert [z[f'C{i}']['status'] for i in range(1,6)]==['PASS','UNVERIFIED','N/A','PASS','PASS']; assert z['verdict']=='UNVERIFIED'
  assert z['t1_status']=='api_failure_not_absence' and z['t1_revision_id'] is None
 d=read(P/'universe_7.jsonl')[0]['fact']; assert d['object']=='2025-04-06' and d['object_qid'] is None
def test_stats_inherited_and_wilson_na():
 old=json.loads(pathlib.Path('data/week5/runs/prompt07f_20261209/combined_statistics.json').read_text(encoding='utf8')); new=json.loads((P/'combined_statistics.json').read_text(encoding='utf8'))
 assert new[:5]==old and len(new)==7
 for x in new:assert x['n_decided']==0 and x['wilson_95'] is None and x['projected_yield'] is None
