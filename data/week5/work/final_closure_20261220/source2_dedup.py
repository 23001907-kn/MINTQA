import json,pathlib,collections,re
p=pathlib.Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');by={x['fact_id']:x for x in facts};state=rd(p/'work/intensive_20261220/fact_identity_all.jsonl');parent=collections.defaultdict(set)
for x in state:
 if x['fact_id'] not in by: continue
 f=by[x['fact_id']]
 if f['source_id']=='1' and x['object_global_id'] and f['relation']=='thu\u1ed9c c\u1ea5p t\u1ec9nh':parent[f['object'].casefold()].add(x['object_global_id'])
old=' (tr\u01b0\u1edbc s\u1eafp x\u1ebfp 2025)';new=' (m\u1edbi 2025)';origin='h\u00ecnh th\u00e0nh t\u1eeb';rows=[];missing=[]
for f in facts:
 if f['source_id']!='2' or f['label']!='New' or f['relation']!=origin:continue
 assert f['subject'].endswith(new) and f['object'].endswith(old)
 s=f['subject'][:-len(new)];o=f['object'][:-len(old)];match=parent[s.casefold()]
 if len(match)!=1:missing.append(s);continue
 # Full legal name, province level and explicit pre-reorganization time identify each former province in NQ 202.
 obj='VN-PROV-T1-'+str(7000000+sorted({x['object'][:-len(old)].casefold() for x in facts if x['source_id']=='2' and x['relation']==origin and x['object'].endswith(old)}).index(o.casefold())+1)
 rows.append({'fact_id':f['fact_id'],'subject_id':next(iter(match)),'object_id':obj,'subject_label':s,'object_label':o,'relation':origin,'legal_scope':'2025 provincial reorganization','qid_status':'NOT_ASSESSED','provenance':{'source_id':'2','doc_url':f['doc_url'],'quote':f['quote']}})
g=collections.defaultdict(list)
for x in rows:g[(x['subject_id'],x['relation'],x['object_id'])].append(x)
unique=[{'subject_id':k[0],'relation':k[1],'object_id':k[2],'representative_fact_id':v[0]['fact_id'],'provenance':[x['provenance']|{'fact_id':x['fact_id']} for x in v]} for k,v in g.items()]
(w/'source2_province_identity.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');(w/'source2_province_unique.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in unique),encoding='utf8')
summary={'extracted':sum(x['source_id']=='2' and x['relation']==origin for x in facts),'matched':len(rows),'subject_count':len({x['subject_id'] for x in rows}),'old_province_count':len({x['object_id'] for x in rows}),'semantic_unique_within_formation_scope':len(unique),'merged_duplicates':len(rows)-len(unique),'unmatched_subjects':missing,'date_caution':'Resolution effective date 2025-06-12 and new government operation 2025-07-01 are distinct; individual inception fact not asserted.'}
(w/'source2_province_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(summary,ensure_ascii=False))
