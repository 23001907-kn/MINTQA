import json
from pathlib import Path
from scripts.week5_source1_02a4 import build,choose,analyze
from src.week5_pipeline import REQUIRED

def test_queue_and_sampling_reproducible():
 queue,facts=build(); a=choose(queue);b=choose(queue)
 assert len(queue)==len({x['clause_id'] for x in queue})==524
 assert len(a)==len({x['clause_id'] for x in a})==60
 assert [x['clause_id'] for x in a]==[x['clause_id'] for x in b]
 assert len({x['province'] for x in a})>=15
 assert {'automated_candidate','review_required'}<={x['parser_status'] for x in a}
 assert all(set(REQUIRED)<=set(x) and x['label_status']=='provisional' and x['check_result']=='not_checked' and x['provenance'][0]['source_verification_status']=='source_unverified' for x in facts)

def test_pdf_review_provenance_and_no_false_promotion():
 root=Path(__file__).resolve().parents[1]/'data/week5/runs/prompt02a4_20261208'
 def load(n):return [json.loads(x) for x in (root/n).read_text(encoding='utf8').splitlines()]
 review=load('batch60_pdf_review.jsonl'); facts=load('source_checked_candidates.jsonl')
 assert len(review)==60 and len({r['clause_id'] for r in review})==60
 assert all(r['source_verification_status']=='verified_source' and r['pdf_pages'] for r in review if r['fact_ids'])
 assert {fid for r in review for fid in r['fact_ids']}=={f['fact_id'] for f in facts}
 assert all(f['provenance'][0]['pdf_page'] and f['provenance'][0]['contribution_scope'] and f['check_result']=='not_checked' for f in facts)

def test_unknown_structure_is_refused():
 pat,units,reason=analyze('Đổi tên xã Cũ thành xã Mới.','xã Mới')
 assert pat is None and units==[] and reason
