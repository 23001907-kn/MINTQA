"""Stage legally corroborated correction; no mutation of the prior run."""
import pathlib,json,re,hashlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2'); base=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
a=[json.loads(x) for x in base.read_text(encoding='utf8').splitlines()];g=next(json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines() if '"resolution": "1674", "clause": 102,' in s)
subject='phường Tiên Sơn (Ninh Bình, mới 2025)'; rec=[]
for i,(obj,scope) in enumerate([('xã Tiên Sơn','toàn bộ diện tích tự nhiên, quy mô dân số'),('phường Tiên Nội','một phần diện tích tự nhiên, quy mô dân số'),('xã Tiên Ngoại','một phần diện tích tự nhiên, quy mô dân số')],1):
 existing=[x['fact_id'] for x in a if x.get('source_id')=='1' and x.get('subject')==subject and x.get('relation')=='hình thành từ' and x.get('object','').casefold().startswith(obj.casefold())]
 if existing:raise RuntimeError(('possible duplicate',obj,existing))
 rec.append({'fact_id':f'S1-1674-102-origin-signed-review-{i:02d}','source_id':'1','domain':'hành chính','label':'New','subject':subject,'subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-06-16','passed_date':'2025-06-16','doc_url':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45119/56828-1-803-804.pdf','quote':' '.join(g['official_clause_text'].split()),'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'review':{'scope':scope,'legal_effective_date':'2025-06-16','new_government_operation_date':'2025-07-01','signed_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1674.pdf','signed_pdf_page':7,'gazette_pdf_page':77,'dedup_status':'subject and names checked against current source1 candidates; full semantic and cross-source dedup pending','identity_status':'pending','new_label_status':'candidate; Wikidata historical check pending'}})
# Use the verified downloaded Gazette URL recorded for this file.
recurl='https://congbao.chinhphu.vn/cong-bao/cong-bao-so-803-804-ngay-24-06-2025-45119.htm'
for r in rec:r['doc_url']=recurl
(P/'1674_102_candidate_correction_stage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rec),encoding='utf8')
print('staged',len(rec),'UNVERIFIED')