import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/batch1000_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
parents=read(w/'parent_mapping.jsonl');cat=read(p/'work/global_bulk_20261220/combined_catalog.jsonl');maps=read(p/'work/global_bulk_20261220/combined_fact_mapping.jsonl');groups=collections.defaultdict(list)
for r in parents:groups[r['object_id']].append(r)
for id,items in groups.items():
 assert len({z['province'] for z in items})==1
 cat.append({'stable_id':id,'official_name':items[0]['object_after'],'entity_type':'tỉnh_thành','administrative_code':None,'old_district':None,'old_province':None,'new_province':items[0]['province'],'valid_from':None,'valid_to':None,'identity_status':'PROVINCE_AT_EVENT_IN_RESOLUTION_CONTEXT_CROSS_SOURCE_UNRESOLVED','verified_qid':None,'evidence':[{'resolution':z['resolution'],'source_url':z['source_url']} for z in items if z is next(t for t in items if t['resolution']==z['resolution'])]})
for r in parents: maps.append({'fact_id':r['fact_id'],'subject_id':r['subject_id'],'relation':r['relation'],'object_id':r['object_id'],'status':r['status']})
assert len(cat)==len({x['stable_id'] for x in cat}) and len(maps)==len({x['fact_id'] for x in maps})==3778
assert len({(x['subject_id'],x['relation'],x['object_id']) for x in maps})==3778
for name,rows in [('entity_catalog.jsonl',cat),('fact_mapping.jsonl',maps)]: (w/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('catalog',len(cat),'facts',len(maps),'province identities',len(groups),'scope-local duplicates',0)

