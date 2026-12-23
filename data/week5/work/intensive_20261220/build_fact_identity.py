import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]; matches=json.loads((w/'subject_code_preview.json').read_text(encoding='utf8'))['matched'];codes={x['local_subject_id']:x for x in matches};mapping=read(p/'work/sprint07_20261218/subject_fact_mapping.jsonl'); existing=read(p/'work/batch1000_20261220/fact_mapping.jsonl');e={x['fact_id']:x for x in existing}; facts={x['fact_id']:x for x in read(p/'delivery_current/candidate_facts_20_fields.jsonl')};out=[]
for row in mapping:
 x=codes.get(row['subject_internal_id']); f=facts.get(row['fact_id'])
 if not x or not f:continue
 # Ensure the fact still points to the same official new subject and province.
 if not f['subject'].startswith(x['official_name']+' ('): continue
 old=e.get(row['fact_id']); out.append({'fact_id':row['fact_id'],'subject_local_id':row['subject_internal_id'],'subject_global_id':'VN-NEW-'+str(6000000+int(x['administrative_code_2025'])),'subject_administrative_code':x['administrative_code_2025'],'subject_identity_status':'RESOLVED_EVENT_2025_NSO_NAME_TYPE_PROVINCE','object_identity_status':'SCOPED_EXISTING_MAPPING_GLOBAL_REVIEW_PENDING' if old else 'UNRESOLVED','object_local_id':old['object_id'] if old else None,'semantic_dedup_status':'GLOBAL_DEDUP_UNRESOLVED','qid_verification_status':'UNVERIFIED','benchmark_verification_status':f['check_result'],'source_url':'https://www.nso.gov.vn/wp-content/uploads/2025/07/19_2025_qd-ttg_30062025-signed-6-143-da-nen.pdf','source_line':x['source_line']})
assert len({x['fact_id'] for x in out})==len(out)
parent=[x for x in out if facts[x['fact_id']]['relation']=='thuộc cấp tỉnh' and x['object_local_id']]
print('candidate subject independent',len(out),'subject unique',len({x['subject_global_id'] for x in out}),'parent both context',len(parent),'other mapped',sum(x['object_local_id'] is not None for x in out)-len(parent))
(w/'fact_identity_new.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
