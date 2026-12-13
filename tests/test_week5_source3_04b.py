import json,hashlib,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'data/week5/runs/prompt04b_20261208'
def rows(n):return [json.loads(x) for x in (O/n).read_text(encoding='utf8').splitlines()]
def test_five_groups_and_distinct_roles():
 g=rows('merger_group_review.jsonl');assert len(g)==5 and all(len(x['predecessors'])==2 for x in g)
 assert all(x['identity_status']=='role_split_qid_pending' for x in g)
def test_cumulative_reuses_old_and_has_provenance():
 f=rows('new_candidates_cumulative.jsonl');assert len(f)==10 and len({x['fact_id'] for x in f})==10
 old=rows('../prompt04a_20261208/new_candidates.jsonl');assert {x['fact_id'] for x in old} <= {x['fact_id'] for x in f}
 assert all(x['quote'] and x['provenance'] and x['label_status']=='provisional' and x['subject_qid'] is None and x['object_qid'] is None and x['effective_date'] is None for x in f)
def test_non_ministry_outside_new_and_no_transfer_updated():
 f=rows('new_candidates_cumulative.jsonl');assert all(x['object']!='Ủy ban Dân tộc' for x in f)
 assert all(x['status']=='relation_pending' for x in rows('transfer_review.jsonl'))
def test_manifest_hashes_and_rerun_safety():
 p=O/'manifest.json'; original=p.read_bytes();m=json.loads(original)
 assert m['new_total_raw']==len(rows('new_candidates_cumulative.jsonl')) and m['new_safe_dedup']==len(rows('new_dedup.jsonl'))
 assert all(hashlib.sha256((R/k).read_bytes()).hexdigest()==v for k,v in m['input_sha256'].items())
 z=subprocess.run([sys.executable,'-B',str(R/'scripts/week5_source3_04b.py')],cwd=R,capture_output=True);assert z.returncode and b'FileExistsError' in z.stderr and p.read_bytes()==original

def test_04c_assesses_original_ids_without_promoting_new():
 c=R/'data/week5/runs/prompt04c_20261209'
 assessed=[json.loads(x) for x in (c/'fact_assessments.jsonl').read_text(encoding='utf8').splitlines()]
 original=rows('new_candidates_cumulative.jsonl')
 assert {x['fact_id'] for x in assessed}=={x['fact_id'] for x in original}
 assert all(x['benchmark_label_status']=='provisional' and x['wikidata_t1_status']=='not_checked' for x in assessed)
 assert sum(x['original_quote_corrupted'] for x in assessed)==sum('?' in (x.get('quote') or '') for x in original)

def test_04c_coverage_and_transfer_never_autopromoted():
 c=R/'data/week5/runs/prompt04c_20261209'
 coverage=[json.loads(x) for x in (c/'agency_coverage.jsonl').read_text(encoding='utf8').splitlines()]
 transfers=[json.loads(x) for x in (c/'transfer_review.jsonl').read_text(encoding='utf8').splitlines()]
 assert len({x['name'] for x in coverage})==len(coverage)==17
 assert all(x['updated_status']=='relation_pending' and x['fact_effective_date'] is None for x in transfers)

def test_04c_replay_does_not_overwrite_or_change_input():
 c=R/'data/week5/runs/prompt04c_20261209'; p=c/'manifest.json'; before=p.read_bytes();m=json.loads(before)
 assert all(hashlib.sha256((R/k).read_bytes()).hexdigest()==v for k,v in m['input_sha256'].items())
 z=subprocess.run([sys.executable,'-B',str(R/'scripts/week5_source3_04b.py'),'--audit-04c'],cwd=R,capture_output=True)
 assert z.returncode and b'FileExistsError' in z.stderr and p.read_bytes()==before


def test_04d_recovered_vietnamese_and_preserves_triples():
 import sys
 sys.path.insert(0,str(R))
 from scripts import week5_source3_04b as pipeline
 c=R/'data/week5/runs/prompt04d_20261209'
 fixed=[json.loads(x) for x in (c/'facts_corrected.jsonl').read_text(encoding='utf8').splitlines()]
 review=[json.loads(x) for x in (c/'quote_review.jsonl').read_text(encoding='utf8').splitlines()]
 old={x['fact_id']:x for x in rows('new_candidates_cumulative.jsonl')}
 assert len(fixed)==len(old) and len({x['fact_id'] for x in fixed})==len(old)
 for f in fixed:
  original=old[f['fact_id']];assert all(f[k]==original[k] for k in ('fact_id','subject','relation','object','subject_qid','object_qid','label_status'))
  if f['fact_id'].startswith('S3-04B-'):
   i=int(f['fact_id'].split('-')[2]);assert f['quote']==pipeline.RECOVERED_QUOTES[i] and '?' not in f['quote'] and any(ord(ch)>127 for ch in f['quote'])
  else:assert f['quote']==original['quote']
 assert sum(x['quote_status']=='quote_verified' for x in review)==8
 assert all(x['source_status']=='source_partially_verified' and x['new_status']=='new_provisional' for x in review)

def test_04d_unicode_roundtrip_and_guard(tmp_path):
 import sys,pytest
 sys.path.insert(0,str(R))
 from scripts import week5_source3_04b as pipeline
 value='Bộ Lao động - Thương binh và Xã hội'
 p=tmp_path/'unicode.jsonl'; data=[{'quote':value},{'question':'Ai là Bộ trưởng?'}]
 pipeline.write(p,data)
 assert [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]==data
 assert value.encode('utf8') in p.read_bytes()
 with pytest.raises(ValueError):pipeline.validate_recovered_quote('B? Lao ??ng')
 with pytest.raises(ValueError):pipeline.validate_recovered_quote('Bộ '+chr(0xfffd))

def test_04d_replay_emits_correct_quotes_in_fresh_run(tmp_path,monkeypatch):
 import sys
 sys.path.insert(0,str(R))
 from scripts import week5_source3_04b as pipeline
 destination=tmp_path/'new_run';monkeypatch.setattr(pipeline,'OUT',destination)
 pipeline.main()
 generated=[json.loads(x) for x in (destination/'new_candidates_cumulative.jsonl').read_text(encoding='utf8').splitlines()]
 for row in generated:
  if row['fact_id'].startswith('S3-04B-'):
   assert row['quote']==pipeline.RECOVERED_QUOTES[int(row['fact_id'].split('-')[2])]

def test_04d_input_hashes_and_replay_protection():
 c=R/'data/week5/runs/prompt04d_20261209';p=c/'manifest.json'; before=p.read_bytes();m=json.loads(before)
 assert all(hashlib.sha256((R/k).read_bytes()).hexdigest()==v for k,v in m['input_sha256'].items())
 z=subprocess.run([sys.executable,'-B',str(R/'scripts/week5_source3_04b.py'),'--audit-04d'],cwd=R,capture_output=True)
 assert z.returncode and p.read_bytes()==before


def test_04d_qid_candidate_labels_restore_without_promotion():
 c=R/'data/week5/runs/prompt04d_20261209'; old=rows('qid_candidate_review.jsonl'); new=[json.loads(x) for x in (c/'qid_candidate_review_corrected.jsonl').read_text(encoding='utf8').splitlines()]
 assert {x['qid_candidate'] for x in old}=={x['qid_candidate'] for x in new}
 assert all('?' not in x['role'] and any(ord(k)>127 for k in x['role']) for x in new)
 assert {x['status'] for x in old}=={x['status'] for x in new}
