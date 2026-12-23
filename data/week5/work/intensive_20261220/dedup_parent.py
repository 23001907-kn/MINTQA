import pathlib,json,collections
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]; facts={x['fact_id']:x for x in read(p/'delivery_current/candidate_facts_20_fields.jsonl')}; states=read(w/'fact_identity_all.jsonl');a=[x for x in states if x['subject_global_id'] and x['object_global_id']];g=collections.defaultdict(list)
for x in a:g[(x['subject_global_id'],facts[x['fact_id']]['relation'],x['object_global_id'])].append(x['fact_id'])
result=[]
for k,ids in sorted(g.items()):result.append({'representative_fact_id':ids[0],'old_fact_ids':ids,'subject_global_id':k[0],'relation':k[1],'object_internal_id':k[2],'dedup_status':'UNIQUE_WITHIN_VERIFIED_PARENT_EVENT_SCOPE','global_dedup_status':'NOT_COMPLETE','benchmark_verified':False})
assert len(a)==len(result)==3136 and all(len(x['old_fact_ids'])==1 for x in result)
(w/'dedup_2025_parent_scope.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in result),encoding='utf8');print('event-scope unique',len(result),'duplicates merged',len(a)-len(result))
