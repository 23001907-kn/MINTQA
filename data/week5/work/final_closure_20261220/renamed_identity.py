import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');by={x['fact_id']:x for x in facts};states=rd(p/'work/intensive_20261220/fact_identity_all.jsonl');parents=collections.defaultdict(set)
for x in states:
 if x['fact_id'] not in by:continue
 f=by[x['fact_id']]
 if f['source_id']=='1' and x['object_global_id'] and f['relation']=='thu\u1ed9c c\u1ea5p t\u1ec9nh':parents[f['object'].casefold()].add(x['object_global_id'])
ann=json.loads((p/'work/intensive_20261220/nso_annex_parsed.json').read_text(encoding='utf8'))['records'];items=[('S1-1660-UPD-KRONGNA-RENAMED-PARENT','24235'),('S1-1671-UPD-BAGIA-RENAMED-PARENT','25114')];out=[]
for fid,code in items:
 f=by[fid];a=next(x for x in ann if x['administrative_code']==code);q=parents[f['object'].casefold()];assert len(q)==1 and a['official_name'].casefold() in f['subject'].casefold();out.append({'fact_id':fid,'subject_id':'VN-UNCHANGED-2025-'+code,'object_id':next(iter(q)),'official_name':a['official_name'],'official_code':code,'nso_line':a['line'],'scope':'same boundary renamed unit, direct parent changed; QIDs not assessed','source':'renamed_scope_evidence.json'})
(w/'renamed_identity.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('renamed identities',len(out))
