import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt06a_20261209'
OLD=R/'data/week5/runs/prompt03c2_20261208'
def read(p): return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_scope():
    rows=read(D/'inventory.jsonl')
    assert len(rows)==22 and len({r['province'] for r in rows})==11
    assert all(r['group']!='merged_new' for r in rows)
def test_reused_keys():
    old=read(OLD/'leadership_review.jsonl'); rows=read(D/'inventory.jsonl')
    assert all(any((r['province'],r['office'])==(o['province'],o['office']) for o in old) for r in rows)
def test_two_legacy_fact_ids():
    facts=read(D/'fact_review.jsonl')
    assert len({f['fact_id'] for f in facts})==len(facts)
    assert sum(f['fact_id'].startswith('S2-') for f in facts)==2
    assert all(not f['benchmark_verified'] for f in facts)
def test_decisions_do_not_imply_effective_dates():
    e=read(D/'timeline_events.jsonl')
    assert len(e)==2 and all(x['effective_date'] is None for x in e)
def test_encoding():
    for p in D.glob('*.jsonl'):
        assert chr(65533) not in p.read_text(encoding='utf-8')
        read(p)
