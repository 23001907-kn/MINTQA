import json,random,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07b_20261209'
O=R/'data/week5/runs/prompt07a_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_dedup_and_provenance():
 u=read(D/'universe_1_v2.jsonl')
 pairs=read(D/'duplicate_confirmed.jsonl')
 assert len(read(O/'universe_1.jsonl'))-len(u)==len(pairs)==9
 byid={x['fact_id']:x for x in u}
 assert all(x['merged_id'] in byid[x['kept_id']]['duplicate_ids'] for x in pairs)
def test_new_sample_reproducible():
 u=read(D/'universe_1_v2.jsonl')
 s=read(D/'sample_1_v2.jsonl')
 expected=random.Random(20261204).sample(u,min(30,len(u)))
 assert sorted(x['fact_id'] for x in s)==sorted(x['fact_id'] for x in expected)
def test_other_samples_unchanged():
 for sid in '2345':assert read(D/('sample_'+sid+'.jsonl'))==read(O/('sample_'+sid+'.jsonl'))
def test_unfinished_not_verdict():
 checks=read(D/'checks_in_progress.jsonl')
 assert len(checks)==29 and all(x['check_status']=='in_progress' and x['verdict'] is None for x in checks)
def test_hash():
 m=json.loads((D/'manifest.json').read_text())
 assert hashlib.sha256((D/'universe_1_v2.jsonl').read_bytes()).hexdigest()==m['universe_1_v2_sha256']
