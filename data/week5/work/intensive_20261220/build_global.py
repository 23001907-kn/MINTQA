import pathlib,json,collections
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];preview=json.loads((w/'subject_code_preview.json').read_text(encoding='utf8'));sub={x['local_subject_id']:x for x in preview['matched']};source=read(p/'work/sprint07_20261218/subject_fact_mapping.jsonl');m={x['fact_id']:x for x in source};prev={x['fact_id']:x for x in read(p/'work/batch1000_20261220/fact_mapping.jsonl')};facts=read(p/'delivery_current/candidate_facts_20_fields.jsonl');base={x['fact_id']:x for x in read(w/'fact_identity_new.jsonl')};
records=[]
for e in preview['matched']:
 records.append({'local_entity_id':e['local_subject_id'],'global_entity_id':'VN-NEW-'+str(6000000+int(e['administrative_code_2025'])),'administrative_code_2025':e['administrative_code_2025'],'official_name':e['official_name'],'province_2025':e['province'],'identity_status':'EXACT_NAME_TYPE_PROVINCE_RESOLVED_AT_2025_EVENT','qid_verified':None,'source_url':'https://www.nso.gov.vn/wp-content/uploads/2025/07/19_2025_qd-ttg_30062025-signed-6-143-da-nen.pdf','source_line':e['source_line'],'legal_context':e['resolution']+' điều 1 khoản '+str(e['clause'])})
assert len(records)==len({x['global_entity_id'] for x in records})==3137
out=[]
for f in facts:
 x=base.get(f['fact_id']); prior=prev.get(f['fact_id']); is_parent=f['source_id']=='1' and f['relation']=='thuộc cấp tỉnh'
 out.append({'fact_id':f['fact_id'],'subject_identity_status':'RESOLVED_2025_EXACT_AUTHORITY' if x else 'UNRESOLVED_OR_NOT_REVIEWED','subject_global_id':x['subject_global_id'] if x else None,'object_identity_status':'RESOLVED_2025_RESOLUTION_CONTEXT' if is_parent and prior else ('PARTIAL_LOCAL_CONTEXT' if prior else 'UNRESOLVED_OR_NOT_REVIEWED'),'object_global_id':prior['object_id'] if is_parent and prior else None,'semantic_dedup_status':'GLOBAL_UNRESOLVED','qid_verification_status':'NOT_ASSESSED_IN_THIS_BATCH','benchmark_verification_status':f['check_result']})
assert len(out)==13491 and len({x['fact_id'] for x in out})==len(out)
for name,rows in [('global_subject_mapping.jsonl',records),('fact_identity_all.jsonl',out)]: (w/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('all facts',len(out),'subjects resolved',sum(x['subject_global_id'] is not None for x in out),'both event identities',sum(x['subject_global_id'] is not None and x['object_global_id'] is not None for x in out))


