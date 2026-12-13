import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07c_20261209'
O=R/'data/week5/runs/prompt07b_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_exact_sample_ids():
 rows=read(D/'verdicts.jsonl')
 assert len(rows)==14
 assert {(x['source_id'],x['fact_id']) for x in rows}=={(s,x['fact_id']) for s in '345' for x in read(O/('sample_'+s+'.jsonl'))}
def test_verdicts_and_traces():
 for r in read(D/'verdicts.jsonl'):
  assert set(r['conditions'])=={'C1','C2','C3','C4','C5'}
  c=list(r['conditions'].values())
  v='FAIL' if 'FAIL' in c else 'UNVERIFIED' if 'UNVERIFIED' in c else 'PASS'
  assert r['verdict']==v and r['evidence_urls'] and r['reason']
  if r['label']=='New':assert r['conditions']['C2']!='PASS'
def test_wilson_empty_decided():
 stats=json.loads((D/'statistics.json').read_text(encoding='utf-8'))
 for s in stats:
  assert s['n_sampled']==s['n_pass']+s['n_fail']+s['n_unverified']
  assert s['n_decided']==0 and s['wilson_lower'] is None and s['projected_yield'] is None
def test_inputs_hash():
 m=json.loads((D/'manifest.json').read_text(encoding='utf-8'))
 for p,h in m['inputs_sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
def test_utf8():
 assert chr(65533) not in (D/'verdicts.jsonl').read_text(encoding='utf-8')
