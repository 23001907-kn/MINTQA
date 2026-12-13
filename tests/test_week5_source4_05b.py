import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'data/week5/runs/prompt05b_20261209'
PREV = ROOT / 'data/week5/runs/prompt05a_20261209'
def read(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()]
def test_inventory():
    rows=read(RUN/'inventory.jsonl')
    assert {r['slot_id'] for r in rows} == {r['slot_id'] for r in read(PREV/'minister_inventory.jsonl')}
    assert sum(r['moment']=='T1' for r in rows)==18
    assert sum(r['moment']=='T2' for r in rows)==14
def test_acting_not_official():
    acting=[r for r in read(RUN/'inventory.jsonl') if r['status']=='acting_only']
    assert len(acting)==1 and acting[0]['official_holder_observed'] is None
def test_candidate_unverified():
    facts=read(RUN/'facts.jsonl')
    assert len(facts)==1 and not facts[0]['benchmark_verified']
    assert facts[0]['subject_qid'] is None and facts[0]['object_qid'] is None
    assert facts[0]['old_value']!=facts[0]['object']
def test_suspension_not_dismissal():
    events=read(RUN/'timeline.jsonl')
    assert any(x['role']=='suspended' for x in events)
    assert all(x.get('effective_date') is None for x in events)
def test_unicode_json():
    for path in RUN.glob('*.jsonl'):
        assert chr(65533) not in path.read_text(encoding='utf-8')
        read(path)
