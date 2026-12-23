import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/global_bulk_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];old=read(p/'work/bulk_20261220/entity_catalog.jsonl');mapped=read(w/'contextual_fact_mapping.jsonl');base=read(p/'work/bulk_20261220/fact_identity_mapping.jsonl');group=collections.defaultdict(list)
for x in mapped:group[x['object_internal_id']].append(x)
new=[]
for id,items in group.items():
 a=items[0]; assert len({z['object_identity_key'] for z in items})==1
 new.append({'stable_id':id,'official_name':a['old_name'],'entity_type':a['old_name'].split(' ')[0] if not a['old_name'].startswith('thị trấn ') else 'thị trấn','administrative_code':None,'old_district':a['old_district'],'old_province':None,'new_province':None,'valid_from':None,'valid_to':None,'identity_status':'CONTEXTUAL_PRE_ARRANGEMENT_WITHIN_RESOLUTION_NOT_GLOBAL','verified_qid':None,'resolution_context':a['resolution'],'evidence':[{'url':z['source_url'],'clause':z['clause'],'fact_id':z['fact_id']} for z in items]})
for x in old:
 if x['identity_status']=='PRE_ARRANGEMENT_CONTEXT_T1_UNCONFIRMED':x['identity_status']='PRE_ARRANGEMENT_2025_CONTEXT_CROSS_SOURCE_UNRESOLVED'
combined=old+new; assert len(new)==415 and len(combined)==len({x['stable_id'] for x in combined})==633
for x in base:x['status']='LOCAL_1657_CONTEXT_GLOBAL_DEDUP_UNRESOLVED'
for x in mapped:base.append({'fact_id':x['fact_id'],'subject_id':x['subject_internal_id'],'relation':'hình thành từ','object_id':x['object_internal_id'],'status':'RESOLUTION_CONTEXT_GLOBAL_DEDUP_UNRESOLVED'})
assert len(base)==643 and len({x['fact_id'] for x in base})==643
for name,rows in [('combined_catalog.jsonl',combined),('combined_fact_mapping.jsonl',base)]: (w/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('633 contextual records; 643 mapped facts; global dedup pending')
