import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'data/week5/runs/prompt03c1_20261208'

def rows():
    return [json.loads(x) for x in (RUN/'administrative_centre_review.jsonl').read_text(encoding='utf8').splitlines()]

def test_inventory_and_roles():
    data=rows()
    assert len(data)==34 and len({x['subject'] for x in data})==34
    assert sum(x['group']=='merged_new' for x in data)==23
    for x in data:
        if x['group']=='merged_new':
            assert x['subject_role_id'] != x['same_name_old_role_id']
            assert 'identity_pending' in x['statuses']

def test_proposals_not_fact_and_provenance_present():
    for x in rows():
        assert x['t2_verified'] is None and not x['updated_eligible'] and not x['updated_candidate']
        assert x['effective_date'] is None
        for evidence in (x.get('t1_old_role'),x.get('t2_proposal'),x.get('t2_observation')):
            if evidence: assert evidence['url'] and evidence['source_date'] and evidence['relation']
    assert not (RUN/'updated_candidates.jsonl').read_text(encoding='utf8')

def test_existing_run_never_overwritten():
    manifest=RUN/'manifest.json'; before=manifest.read_bytes()
    p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/week5_source2_03c1.py')],cwd=ROOT,capture_output=True)
    assert p.returncode != 0 and b'FileExistsError' in p.stderr
    assert manifest.read_bytes()==before