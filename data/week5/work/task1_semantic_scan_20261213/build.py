import json,hashlib,collections,copy
from pathlib import Path
P=Path('data/week5'); OUT=P/'work/task1_semantic_scan_20261213'; ST=P/'work/task1_delivery_1656_20261213'
old=[json.loads(x) for x in (OUT/'baseline_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
flags=[json.loads(x) for x in (OUT/'all_flags_scan.jsonl').read_text(encoding='utf8').splitlines()]
parents={x['fact_id']:x for x in old}
expected={
 14:[('phường Chương Dương','whole'),('phường Phúc Tân','whole'),('phường Phúc Xá','whole'),('phường Nhật Tân','partial'),('phường Phú Thượng','partial'),('phường Quảng An','partial'),('phường Thanh Lương','partial'),('phường Tứ Liên','partial'),('phường Yên Phụ','partial'),('phường Bồ Đề','partial'),('phường Ngọc Thụy','partial'),('phường Bạch Đằng','remainder')],
 15:[('phường Lĩnh Nam','partial'),('phường Thanh Trì','partial'),('phường Trần Phú','partial'),('phường Yên Sở','partial'),('phường Thanh Lương','remainder')],
 16:[('phường Giáp Bát','partial'),('phường Hoàng Liệt','partial'),('phường Hoàng Văn Thụ','partial'),('phường Lĩnh Nam','partial'),('phường Tân Mai','partial'),('phường Thịnh Liệt','partial'),('phường Tương Mai','partial'),('phường Trần Phú','partial'),('phường Vĩnh Hưng','partial'),('phường Yên Sở','partial')]}
for cl, units in expected.items():
 actual=[(x['object_candidate'],x['scope_candidate']) for x in flags if x['resolution']=='1656' and x['clause']==cl]
 assert actual==units
pdf=P/'runs/prompt02a_20261208/signed_resolutions/1656.pdf'
sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
new=[];evidence=[];classes=[];idx=collections.Counter()
for x in flags:
 row=copy.deepcopy(x)
 if x['scan_status']=='MATCHED_EXISTING':row['classification']='MATCHED_EXISTING'
 elif x['resolution']=='1656' and x['clause'] in expected:
  assert x['scan_status']=='NO_SAME_NAME_IN_CANDIDATE'
  cl=x['clause'];idx[cl]+=1
  parent=parents['S1-1656-%03d-parent'%cl]
  fid='S1-1656-%03d-origin-signed-task1-%02d'%(cl,idx[cl])
  r={'fact_id':fid,'source_id':'1','domain':'hành chính','relation':'hình thành từ','label':'New','subject':parent['subject'],'subject_qid':None,'object':x['object_candidate']+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'effective_date':None,'passed_date':parent['passed_date'],'doc_url':parent['doc_url'],'intermediate_values':[],'quote':' '.join(x['official_clause_text'].split()),'access_date':None,'label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None}
  assert set(r)==set(parent) and not any(f['fact_id']==fid for f in old)
  row['classification']='MISSING_FACT';row['added_candidate_id']=fid
  row['finding']='Source relation absent from candidate before this run; legal text verified, identity, QID, New status and date remain unverified.'
  basis='area_only' if (cl==14 and x['object_candidate'] in ('phường Bồ Đề','phường Ngọc Thụy')) or (cl==15 and x['object_candidate']=='phường Yên Sở') else ('remainder_unspecified' if x['scope_candidate']=='remainder' else 'area_and_population')
  ev={'fact_id':fid,'resolution':'1656/NQ-UBTVQH15','article':1,'clause':cl,'signed_pdf':str(pdf),'signed_pdf_page':3,'signed_pdf_sha256':sha,'gazette':x['official_gazette_file'],'gazette_sha256':x['official_gazette_pdf_sha256'],'official_clause_text':x['official_clause_text'],'source_url':parent['doc_url'],'subject_parent_fact_id':parent['fact_id'],'contribution_scope':x['scope_candidate'],'scope_basis':basis,'fact_effective_date':None,'document_effective_date':'2025-06-16','government_operation_start':'2025-07-01','identity_status':'pending','new_status':'pending T1 Wikidata review','dedup_status':'no same normalized name pair in candidate; semantic identity pending'}
  new.append(r);evidence.append(ev)
 else:
  row['classification']='UNRESOLVED'
  row['finding']='Automated name and same-parser agreement do not independently establish identity, scope and semantic absence.'
 classes.append(row)
assert len(flags)==1354 and len(new)==27 and len(classes)==1354
assert len({x['fact_id'] for x in old+new})==len(old)+len(new)
ST.mkdir(parents=True,exist_ok=True)
(OUT/'classifications.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in classes),encoding='utf8')
(OUT/'signed_new_evidence.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in evidence),encoding='utf8')
(OUT/'new_candidate_facts.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in new),encoding='utf8')
(ST/'candidate_facts_20_fields.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in old+new),encoding='utf8')
working=[json.loads(x) for x in (P/'work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
assert {x['fact_id'] for x in working}-{x['fact_id'] for x in old}=={'S1-1679-003-parent'}
for r,ev in zip(new,evidence):
 extended=copy.deepcopy(r);extended['provenance']=[ev];extended['review']={'identity':'pending','new':'pending Wikidata T1','date':'pending relation effective date','dedup':'no matching normalized name pair; semantic identity pending'}
 working.append(extended)
(OUT/'working_candidate_facts.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in working),encoding='utf8')
print('classifications',dict(collections.Counter(x['classification'] for x in classes)),'candidate',len(old),'->',len(old)+len(new),'working',len(working))
