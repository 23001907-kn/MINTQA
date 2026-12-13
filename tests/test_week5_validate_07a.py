import json,random,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07a_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_samples_reproducible():
 for sid in '12345':
  u=read(D/('universe_'+sid+'.jsonl'))
  s=read(D/('sample_'+sid+'.jsonl'))
  expected=random.Random(20261204).sample(u,min(30,len(u)))
  assert sorted(x['fact_id'] for x in s)==sorted(x['fact_id'] for x in expected)
  assert len({x['fact_id'] for x in s})==len(s)
def test_hashes_match():
 for row in json.loads((D/'universe_statistics.json').read_text(encoding='utf-8')):
  p=D/('universe_'+row['source_id']+'.jsonl')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==row['universe_sha256']
def test_no_unchecked_verdicts():
 for sid in '12345':
  assert all(x['check_status']=='not_started' for x in read(D/('sample_'+sid+'.jsonl')))
def test_shared_ids():
 a={x['fact_id'] for x in read(D/'universe_2.jsonl')}
 b={x['fact_id'] for x in read(D/'universe_5.jsonl')}
 assert len(a&b)==2
