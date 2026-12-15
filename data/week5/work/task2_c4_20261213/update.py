import json, hashlib
from pathlib import Path
ROOT=Path.cwd(); W=ROOT/'data/week5'; OUT=W/'work/task2_c4_20261213'
cases={'S1-1657-024-parent':('VN-NEW-81657024','VN-NEW-88000001',2,24),'S1-1662-082-parent':('VN-NEW-81662082','VN-NEW-88000003',6,17),'S1-1677-086-parent':('VN-NEW-81677086','VN-NEW-991011',7,11),'S1-1678-033-parent':('VN-NEW-81678033','VN-NEW-88000002',3,24),'S1-1679-032-parent':('VN-NEW-81679032','VN-NEW-990005',3,24),'S1-1683-036-parent':('VN-NEW-81683036','VN-NEW-991003',3,3),'S1-1685-130-parent':('VN-NEW-81685130','VN-NEW-991016',11,16)}
rows=[json.loads(x) for x in (W/'work/task2_source3_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines() if x]
assert len(rows)==77
registry=[]; changes=[]
for r in rows:
 fid=r['fact_id']
 if fid in cases:
  sid,oid,page,clause=cases[fid]; c=r['conditions']['C4']; c1=r['conditions']['C1']['evidence']
  assert c['status']=='UNKNOWN' and c1['page']==page
  pdf=ROOT/c1['pdf_path']; assert pdf.is_file()
  e={'subject_temp_id':sid,'object_temp_id':oid,'is_wikidata_qid':False,'subject_identity':r['subject'],'object_identity':r['object'],'subject_resolution':c1['resolution'],'subject_article':c1['article'],'subject_clause':c1['clause'],'subject_pdf':c1['pdf_path'],'subject_pdf_page':page,'subject_pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'subject_quote':c1['quote'],'subject_url':c1['url'],'object_resolution':'202/2025/QH15','object_article':1,'object_clause':clause,'object_pdf':'data/week5/runs/week5_completion_20261212/qd_202_2025.pdf','object_pdf_page':4 if clause==24 else (3 if clause in (16,17) else (1 if clause==3 else 2)),'object_url':'https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf','reason':'Legal identity based on resolution and component units; temporary ID is not QID or evidence for C2.'}
  c.update(status='PASS',evidence=e)
  r['missing_evidence']=[x for x in r['missing_evidence'] if x['condition']!='C4']
  registry.append({'id':sid,'name':r['subject'],'basis':c1['resolution']+' Article 1 clause '+str(c1['clause']),'is_wikidata_qid':False})
  changes.append({'source_id':r['source_id'],'fact_id':fid,'condition':'C4','before':'UNKNOWN','after':'PASS','verdict_before':r['verdict'],'verdict_after':r['verdict'],'evidence':e})
 if fid=='S7-09B-F1-JPN2025-DATE':
  c=r['conditions']['C2']; assert c['status']=='UNKNOWN'
  e={'reason':'T1 revision has P580 04/04 and P582 06/04/2025, no P585; semantic equivalence of scheduled event end and actual race date remains undecided.','qid':'Q128426003','revision_id':2281058729,'revision_timestamp':'2024-11-29T06:24:29Z','revision_url':'https://www.wikidata.org/w/index.php?oldid=2281058729','prior_evidence':'data/week5/runs/week5_final_sync_20261212/f1_date_review.json'}
  c['evidence']=e
  for x in r['missing_evidence']:
   if x['condition']=='C2': x['evidence']=e
  changes.append({'source_id':'7','fact_id':fid,'condition':'C2','before':'UNKNOWN','after':'UNKNOWN','verdict_before':r['verdict'],'verdict_after':r['verdict'],'evidence':e})
registry += [{'id':'VN-NEW-88000001','name':'Cao Bang province, unchanged 2025','basis':'202/2025/QH15 Article 1 clause 24','is_wikidata_qid':False},{'id':'VN-NEW-88000002','name':'Nghe An province, unchanged 2025','basis':'202/2025/QH15 Article 1 clause 24','is_wikidata_qid':False},{'id':'VN-NEW-88000003','name':'Dong Nai province, new 2025','basis':'202/2025/QH15 Article 1 clause 17','is_wikidata_qid':False}]
assert len(changes)==8 and len({(r['source_id'],r['fact_id']) for r in rows})==77
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'sample_reviews_updated.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
(OUT/'identity_registry_delta.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(OUT/'condition_changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('visits:',len(rows),'changes:',len(changes))
