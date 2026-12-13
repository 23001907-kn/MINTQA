import json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; O=R/'data/week5/runs/prompt03c2_20261208'
def load(n): return [json.loads(s) for s in (O/n).read_text(encoding='utf8').splitlines()]
def test_coverage_and_new_identity():
 r=load('leadership_review.jsonl'); assert len(r)==68 and len({(x['province'],x['office']) for x in r})==68
 assert sum(x['group']=='merged_new' for x in r)==46
 assert all(x['t1_status']=='not_applicable_new_entity' and x['t1'] is None for x in r if x['group']=='merged_new')
 assert all(x['t2'] is None for x in r)
def test_two_known_facts_reuse_ids_and_evidence():
 fs=load('updated_candidate_review.jsonl'); assert len(fs)==2
 assert {x['effective_date'] for x in fs}=={'2025-09-23','2025-06-24'}
 assert all(x['label_status']=='provisional' and x['t1_evidence'] and x['t2_evidence'] and x['provenance'] for x in fs)
 assert all(x['subject_qid'] is None and x['object_qid'] is None for x in fs)
def test_run_does_not_overwrite():
 p=O/'manifest.json'; a=p.read_bytes(); r=subprocess.run([sys.executable,'-B',str(R/'scripts/week5_source2_03c2.py')],cwd=R,capture_output=True)
 assert r.returncode and b'FileExistsError' in r.stderr and p.read_bytes()==a