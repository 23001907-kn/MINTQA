import json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';f=p/'delivery_current/candidate_facts_20_fields.jsonl';rows=[json.loads(s) for s in f.read_text(encoding='utf8').splitlines()];ids={'S3-04A-NNMT-01','S3-04A-NNMT-02'};out=[]
for x in rows:
 if x['fact_id'] not in ids:continue
 assert x['effective_date'] is None and x['passed_date'] is None
 x['effective_date']='2025-03-01';x['passed_date']='2025-02-18';oid={'S3-04A-NNMT-01':'VN-MINISTRY-T1-NATURAL-RESOURCES-ENVIRONMENT','S3-04A-NNMT-02':'VN-MINISTRY-T1-AGRICULTURE-RURAL-DEVELOPMENT'}[x['fact_id']];out.append({'fact_id':x['fact_id'],'subject_id':'VN-MINISTRY-2025-AGRICULTURE-ENVIRONMENT','object_id':oid,'relation':x['relation'],'effective_date':'2025-03-01','passed_date':'2025-02-18','evidence':['https://botruong.mae.gov.vn/SMPT_Publishing_UC/KhaiThac/TinTuc/pInTinTuc.aspx?ItemID=2541&UrlList=','https://dwrm.mae.gov.vn/Pages/chi-tiet-tin-tuc.aspx?ItemID=16024','https://dhtn.ttxvn.org.vn/Images/files/Ngh%E1%BB%8B%20quy%E1%BA%BFt-176-2025-QH15.pdf#page=1'],'status':'IDENTITY_AND_EFFECTIVE_DATE_IN_FORMATION_SCOPE_C2_NOT_ASSESSED'})
assert len(out)==2;f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');(w/'source3_new_ministry_identity.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('source 3 formation facts',len(out))
