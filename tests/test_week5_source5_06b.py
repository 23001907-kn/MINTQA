import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt06b_20261209'
P=R/'data/week5/runs/prompt06a_20261209'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_scope_and_legacy_keys():
    rows=read(D/'review.jsonl')
    old=read(P/'inventory.jsonl')
    assert len(rows)==18 and len({tuple(r['legacy_key']) for r in rows})==18
    assert all(any(r['legacy_key']==x['legacy_key'] for x in old) for r in rows)
def test_hue_identity_pending():
    assert sum(r['identity_pending'] for r in read(D/'review.jsonl'))==2
def test_inherited_facts_unchanged():
    assert read(D/'inherited_facts.jsonl')==read(P/'fact_review.jsonl')
def test_no_benchmark_claim():
    assert all(not r['benchmark_verified'] for r in read(D/'review.jsonl'))
def test_utf8():
    for p in D.glob('*.jsonl'):
        assert chr(65533) not in p.read_text(encoding='utf-8')
        read(p)
