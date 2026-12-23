import json,collections,re,unicodedata,pathlib,hashlib
p=pathlib.Path('data/week5'); out=p/'work/global_bulk_20261220'; d=p/'delivery_current';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
f=read(d/'candidate_facts_20_fields.jsonl'); by={x['fact_id']:x for x in f}; audit=read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl');mapping={x['fact_id']:x for x in read(p/'work/sprint07_20261218/subject_fact_mapping.jsonl')}; evid={}
for a in audit:
 for fid in a.get('origin_ids',[]):
  if fid in evid: evid[fid]=None
  else:evid[fid]=a
norm=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').casefold()).strip()
result=[];reason=collections.Counter()
for x in f:
 if x['source_id']!='1' or x['relation']!='hình thành từ':continue
 m=re.fullmatch(r'\s*(xã|phường|thị trấn)\s+(.+?)\s*\(((?:huyện|thành phố|thị xã)\s+[^()]+)\)\s*\(trước sắp xếp; cần định danh\)\s*',x['object'],re.I)
 if not m:continue
 if x['fact_id'] not in mapping:reason['missing_subject_mapping']+=1;continue
 a=evid.get(x['fact_id'])
 if not a or not a.get('source_quote'):reason['missing_clause_evidence']+=1;continue
 if a['resolution']=='1657':continue
 kind,name,area=m.groups();phrase=norm(f'{kind} {name} ({area})');q=norm(a['source_quote']); q=re.sub(r'\s+\(', ' (',q)
 if phrase not in q:reason['not_explicit_in_signed_clause_quote']+=1;continue
 if a['subject']!=x['subject']:reason['subject_mismatch']+=1;continue
 # IDs are scoped to one resolution; no cross-province identity inferred.
 key='|'.join([a['resolution'],norm(kind),norm(name),norm(area)])
 result.append({'fact_id':x['fact_id'],'resolution':a['resolution'],'clause':a['clause'],'subject_internal_id':mapping[x['fact_id']]['subject_internal_id'],'object_identity_key':key,'old_name':kind+' '+name,'old_district':area,'object_status':'CONTEXT_IN_RESOLUTION_NOT_GLOBAL','source_quote':a['source_quote'],'source_url':x['doc_url']})
keys=sorted({x['object_identity_key'] for x in result}); ids={k:'VN-NEW-'+str(4000000+i) for i,k in enumerate(keys,1)}
for x in result:x['object_internal_id']=ids[x['object_identity_key']]
groups=collections.defaultdict(list)
for x in result: groups[(x['subject_internal_id'],'hình thành từ',x['object_internal_id'])].append(x['fact_id'])
dups=[{'subject_id':k[0],'relation':k[1],'object_id':k[2],'fact_ids':v,'status':'REVIEW_NOT_MERGED'} for k,v in groups.items() if len(v)>1]
(out/'mapping_preview.json').write_text(json.dumps({'records':result,'duplicate_groups':dups,'excluded':dict(reason)},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'mapped_mentions':len(result),'unique_context_entities':len(keys),'resolutions':len({x['resolution'] for x in result}),'duplicate_groups':len(dups),'excluded':dict(reason),'by_resolution':dict(collections.Counter(x['resolution'] for x in result))},ensure_ascii=False,indent=2))
