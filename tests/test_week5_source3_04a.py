import json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]; O=R/'data/week5/runs/prompt04a_20261208'
def load(n):return [json.loads(x) for x in (O/n).read_text(encoding='utf8').splitlines()]
def test_inventory_complete_per_two_resolutions():
 x=load('agency_inventory.jsonl'); assert len(x)==39 and sum(r['moment']=='T1' for r in x)==22 and sum(r['moment']=='T2' for r in x)==17
 assert sum(r['moment']=='T1' and r['type']=='bộ' for r in x)==18
 assert sum(r['moment']=='T2' and r['type']=='bộ' for r in x)==14
def test_new_is_provisional_has_provenance_and_no_fake_ids():
 x=load('new_candidates.jsonl'); assert len(x)==2 and len({r['object'] for r in x})==2
 assert all(r['label_status']=='provisional' and r['effective_date'] is None and r['subject_qid'] is None and r['object_qid'] is None and len(r['provenance'])>=2 for r in x)
def test_multivalued_review_not_updated_fact():
 assert all(x['status']=='relation_pending' for x in load('organization_review.jsonl'))
def test_run_does_not_overwrite():
 p=O/'manifest.json'; before=p.read_bytes(); z=subprocess.run([sys.executable,'-B',str(R/'scripts/week5_source3_04a.py')],cwd=R,capture_output=True)
 assert z.returncode and b'FileExistsError' in z.stderr and before==p.read_bytes()