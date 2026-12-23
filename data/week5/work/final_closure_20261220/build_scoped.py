import json, pathlib, collections, re
p=pathlib.Path('data/week5'); w=p/'work/final_closure_20261220'; read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
facts=read(p/'delivery_current/candidate_facts_20_fields.jsonl'); state={x['fact_id']:x for x in read(p/'work/intensive_20261220/fact_identity_all.jsonl')}; prior={x['fact_id']:x for x in read(p/'work/batch1000_20261220/fact_mapping.jsonl')};context={x['fact_id']:x for x in read(p/'work/global_bulk_20261220/contextual_fact_mapping.jsonl')}; groups=collections.defaultdict(list); results=[]
source5={x['fact_id']:x for x in read(w/'source5_langson_identity.jsonl')}
source3={x['fact_id']:x for x in read(w/'source3_new_ministry_identity.jsonl')}
renamed={x['fact_id']:x for x in read(w/'renamed_identity.jsonl')}
source4={x['representative_fact_id']:x for x in read(w/'source4_foreign_unique.jsonl')}
unchanged={x['fact_id']:x for x in read(w/'unchanged_identity.jsonl')}
source2={x['fact_id']:x for x in read(w/'source2_province_identity.jsonl')}
origin='h\u00ecnh th\u00e0nh t\u1eeb'
for f in facts:
 s=state.get(f['fact_id'],{'subject_global_id':None,'object_global_id':None}); subject=s['subject_global_id']; obj=s['object_global_id']; x=prior.get(f['fact_id']); scope='2025_PARENT_EVENT' if obj else None
 if not obj and x and f['relation']==origin:
  obj=x['object_id']; scope='RESOLUTION_LOCAL_PREDECESSOR'
 if f['fact_id'].startswith('S1-1683-078-origin-closure-'):
  subject=state['S1-1683-078-parent']['subject_global_id']
 if f['fact_id'].startswith('S1-1656-') and '-origin-closure-' in f['fact_id']:
  clause=f['fact_id'].split('-')[2]; subject=state.get('S1-1656-'+clause+'-parent',{}).get('subject_global_id')
 if f['fact_id'].startswith(('S1-1685-016-origin-closure-','S1-1685-040-origin-closure-','S1-1685-061-origin-closure-','S1-1685-120-origin-closure-','S1-1685-122-origin-closure-','S1-1685-143-origin-closure-')):
  clause=f['fact_id'].split('-')[2]; subject=state['S1-1685-'+clause+'-parent']['subject_global_id']
 if f['fact_id'].startswith('S1-1664-032-origin-closure-'):
  subject=state['S1-1664-032-parent']['subject_global_id']
 if f['fact_id'].startswith('S1-1686-046-origin-closure-'):
  subject=state['S1-1686-046-parent']['subject_global_id']
 if f['fact_id'].startswith(('S1-1687-052-origin-closure-','S1-1687-107-origin-closure-','S1-1687-108-origin-closure-')):
  clause=f['fact_id'].split('-')[2]; subject=state['S1-1687-'+clause+'-parent']['subject_global_id']
 if f['fact_id'].startswith(('S1-1660-066-origin-closure-','S1-1660-089-origin-closure-')):
  clause=f['fact_id'].split('-')[2]; subject=state['S1-1660-'+clause+'-parent']['subject_global_id']
 if f['fact_id'].startswith('S1-1665-063-origin-closure-'):
  subject=state['S1-1665-063-parent']['subject_global_id']
 if f['fact_id'] in source5:
  subject=source5[f['fact_id']]['subject_id']; obj=source5[f['fact_id']]['object_id']; scope='LANGSON_PERSONNEL'
 if f['fact_id'] in source3:
  subject=source3[f['fact_id']]['subject_id']; obj=source3[f['fact_id']]['object_id']; scope='NEW_AGRICULTURE_MINISTRY_FORMATION'
 if f['fact_id'] in renamed:
  subject=renamed[f['fact_id']]['subject_id']; obj=renamed[f['fact_id']]['object_id']; scope='RENAMED_SAME_BOUNDARY_PARENT'
 if f['fact_id'] in source4:
  subject=source4[f['fact_id']]['subject_internal_id']; obj=source4[f['fact_id']]['object_internal_id']; scope='FOREIGN_MINISTRY_PERSONNEL'
 if f['fact_id'] in unchanged and f['fact_id'] not in renamed:
  subject=unchanged[f['fact_id']]['subject_id']; obj=unchanged[f['fact_id']]['object_id']; scope='UNCHANGED_COMMUNE_2025_PARENT'
 if f['fact_id'] in source2:
  subject=source2[f['fact_id']]['subject_id']; obj=source2[f['fact_id']]['object_id']; scope='2025_PROVINCE_FORMATION'
 status='both' if subject and obj else ('subject_only' if subject else ('object_only' if obj else 'neither'))
 row={'fact_id':f['fact_id'],'subject_id':subject,'object_id':obj,'identity_status':status,'identity_scope':scope,'object_context':context.get(f['fact_id']),'qid_verification_in_this_pass':'NOT_ASSESSED','benchmark_verdict':f['check_result']}
 results.append(row)
 if status=='both':groups[(subject,f['relation'],obj,scope)].append(f)
unique=[]
for (s,r,o,scope),items in sorted(groups.items()):
 unique.append({'subject_id':s,'relation':r,'object_id':o,'identity_scope':scope,'representative_fact_id':items[0]['fact_id'],'provenance':[{'fact_id':x['fact_id'],'source_id':x['source_id'],'doc_url':x['doc_url'],'quote':x['quote']} for x in items],'global_dedup_complete':False})
counts=collections.Counter(x['identity_status'] for x in results); duplicate_groups=[x for x in unique if len(x['provenance'])>1]
for name,rows in [('identity_scoped.jsonl',results),('unique_scoped.jsonl',unique),('duplicate_groups.jsonl',duplicate_groups)]: (w/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
summary={'scope':'event parent identities; predecessor identities local to resolution; not complete global dedup','candidate_count':len(facts),'identity_counts':dict(counts),'both_by_scope':dict(collections.Counter(x['identity_scope'] for x in results if x['identity_status']=='both')),'unique_triples_in_local_scopes':len(unique),'duplicate_groups_merged':len(duplicate_groups),'duplicate_rows_merged':sum(len(x['provenance'])-1 for x in duplicate_groups),'remaining_ambiguity':'Predecessor IDs from different resolutions cannot be merged without independent legal identity evidence. Secondary crosswalk alone is not official proof.','benchmark_or_qid_verification':'not established by this process'}
(w/'scoped_identity_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(summary,ensure_ascii=False))
