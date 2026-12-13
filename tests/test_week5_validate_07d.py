import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07d_20261209'
O=R/'data/week5/runs/prompt07b_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_first_ten():
 assert [r['fact_id'] for r in read(D/'verdicts.jsonl')]==[r['fact_id'] for r in read(O/'sample_2.jsonl')[:10]]
def test_independent_checks():
 for r in read(D/'verdicts.jsonl'):
  c=r['conditions']
  assert set(c)=={'C1','C2','C3','C4','C5'}
  assert r['verdict']==('FAIL' if 'FAIL' in c.values() else 'UNVERIFIED' if 'UNVERIFIED' in c.values() else 'PASS')
  if r['label']=='New':
   assert c['C1']=='PASS' and c['C2']=='UNVERIFIED' and c['C3']=='N/A'
   assert r['condition_evidence']['C1']['page'] in (1,2)
   assert r['condition_evidence']['C5']['question']
  else: assert c['C2']=='N/A'
def test_hash_inputs():
 m=json.loads((D/'manifest.json').read_text())
 for p,h in m['inputs_sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
def test_utf8():
 assert chr(65533) not in (D/'verdicts.jsonl').read_text(encoding='utf-8')
def test_statistics():
 s=json.loads((D/'statistics.json').read_text(encoding='utf-8'))
 assert s['n']==10 and s['conditions']['C1']['PASS']==9 and s['source2_wilson'] is None
