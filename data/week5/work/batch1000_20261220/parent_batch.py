import json,pathlib,unicodedata,re,collections
p=pathlib.Path('data/week5');w=p/'work/batch1000_20261220';d=p/'delivery_current';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
f=read(d/'candidate_facts_20_fields.jsonl'); old={x['fact_id'] for x in read(p/'work/global_bulk_20261220/combined_fact_mapping.jsonl')};sub={x['fact_id']:x for x in read(p/'work/sprint07_20261218/subject_fact_mapping.jsonl')}; audit=read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl'); prov={x['resolution']:x['province'] for x in json.loads((p/'work/sprint07_20261218/resolution_status_34.json').read_text(encoding='utf8'))};
key=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').casefold()).strip()
loc={}
for a in audit:
 for fid in a.get('parent_ids',[]):
  if fid in loc:loc[fid]=None
  else:loc[fid]=a
names=sorted({key(v) for v in prov.values()}); ids={v:('VN-NEW-3200001' if v=='cao bằng' else 'VN-NEW-'+str(5000001+i)) for i,v in enumerate(names)}
res=[];reject=collections.Counter()
for x in f:
 if x['source_id']!='1' or x['relation']!='thuộc cấp tỉnh' or x['fact_id'] in old:continue
 a=loc.get(x['fact_id']);m=sub.get(x['fact_id']);
 if not a or not m:reject['missing_mapping_or_clause']+=1;continue
 r=a['resolution'];subject=key(re.sub(r'\s*\([^)]*mới 2025\)\s*$','',x['subject'])); quote=key(a['source_quote']);province=prov.get(r)
 if a['subject']!=x['subject'] or not province or key(x['object'])!=key(province):reject['subject_or_province_mismatch']+=1;continue
 if subject not in quote:reject['subject_not_in_clause']+=1;continue
 # Scope from source-level official legal instrument, not a transitive pre-2025 relation.
 first=(p/'source1'/f'{r}.txt').read_text(encoding='utf8').splitlines()[0]
 if key(province) not in key(first):reject['province_not_in_heading']+=1;continue
 res.append({'fact_id':x['fact_id'],'resolution':r,'clause':a['clause'],'subject_id':m['subject_internal_id'],'relation':x['relation'],'object_id':ids[key(province)],'province':province,'source_heading':first,'source_quote':a['source_quote'],'source_url':x['doc_url'],'status':'RESOLVED_PROVINCE_AT_EVENT_CONTEXT_NOT_BENCHMARK','scope':'subject created by resolution clause; direct provincial scope, 2025'})
assert len({x['fact_id'] for x in res})==len(res)
groups=collections.Counter((x['subject_id'],x['relation'],x['object_id']) for x in res)
(w/'parent_preview.json').write_text(json.dumps({'records':res,'rejected':dict(reject)},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'eligible':len(res),'rejected':dict(reject),'distinct_resolutions':len({x['resolution'] for x in res}),'provinces':len({x['object_id'] for x in res}),'duplicate_keys':sum(n-1 for n in groups.values() if n>1)},ensure_ascii=False))
