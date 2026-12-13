"""Correct source 1687/59 candidates in a new staging overlay; never overwrite inputs."""
import json,pathlib,copy
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
old={x['fact_id']:x for x in (json.loads(s) for s in B.read_text(encoding='utf8').splitlines()) if x['fact_id'].startswith('S1-1687-059-')}
assert set(old)=={'S1-1687-059-origin-1','S1-1687-059-origin-2','S1-1687-059-origin-3','S1-1687-059-parent'}
g=next(x for x in (json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()) if x['resolution']=='1687' and x['clause']==59)
choices=[('S1-1687-059-origin-1','thị trấn Châu Thành (huyện Châu Thành, tỉnh Bến Tre)'),('S1-1687-059-origin-2','xã Tường Đa'),('S1-1687-059-origin-3','xã Phú Túc'),('S1-1687-059-origin-tan-thach-signed','xã Tân Thạch')]
out=[]
for fid,obj in choices:
 is_new=fid not in old; row=copy.deepcopy(old['S1-1687-059-origin-1'] if is_new else old[fid]);prior=None if is_new else row['object'];row['fact_id']=fid;row['object']=obj+' (trước sắp xếp; cần định danh)';row['object_qid']=None;row['quote']=' '.join(g['official_clause_text'].split());row['check_result']='UNVERIFIED';row['fail_reason']=None
 row['source_correction']={'reason':'Signed PDF and Gazette list one town and three communes; original parser joined two names and inherited the town type.','prior_object':prior,'signed_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1687.pdf','signed_pdf_page':5,'gazette_pdf':g['official_gazette_file'],'gazette_pdf_page':91,'gazette_sha256':g['official_gazette_pdf_sha256'],'is_new_candidate':is_new,'identity_and_wikidata_status':'UNVERIFIED','dedup_status':'full semantic and cross-source dedup pending'}
 out.append(row)
(P/'source1_1687_059_correction_overlay.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('corrected',3,'new_candidate',1)