import json,pathlib,re,unicodedata,collections
p=pathlib.Path('data/week5');w=p/'work/batch1000_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];q=read(w/'parent_unresolved.jsonl');facts={x['fact_id']:x for x in read(p/'delivery_current/candidate_facts_20_fields.jsonl')}; entities=read(p/'work/sprint05_20261218/source1_new_subject_entities.jsonl');by={}
for e in entities:
 for fid in e['candidate_ids']:
  if fid in by:by[fid]=None
  else:by[fid]=e
prov={x['resolution']:x['province'] for x in json.loads((p/'work/sprint07_20261218/resolution_status_34.json').read_text(encoding='utf8'))};n=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').casefold()).strip();ps=sorted({n(v) for v in prov.values()});ids={v:('VN-NEW-3200001' if v=='cao bằng' else 'VN-NEW-'+str(5000001+i)) for i,v in enumerate(ps)};out=[];skip=[]
for t in q:
 fid=t['fact_id'];x=facts[fid];e=by.get(fid)
 if not e:skip.append((fid,'subject_not_unique'));continue
 r=e['resolution'];subject=n(re.sub(r'\s*\([^)]*mới 2025\)\s*$','',x['subject']));quote=n(e['source_quote']);province=prov.get(r);heading=(p/'source1'/f'{r}.txt').read_text(encoding='utf8').splitlines()[0]
 if subject!=n(e['name']) or not province or n(x['object'])!=n(province) or n(province) not in n(heading) or 'tên gọi là '+subject not in quote:skip.append((fid,'evidence_mismatch'));continue
 out.append({'fact_id':fid,'resolution':r,'clause':e['clause'],'subject_id':e['internal_id'],'relation':x['relation'],'object_id':ids[n(province)],'province':province,'source_heading':heading,'source_quote':e['source_quote'],'source_url':e['source_url'],'status':'RESOLVED_PROVINCE_AT_EVENT_CONTEXT_NOT_BENCHMARK','scope':'source subject clause and resolution provincial jurisdiction'})
assert len({x['fact_id'] for x in out})==len(out)
(w/'exception_preview.json').write_text(json.dumps({'records':out,'unresolved':skip},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'tried':len(q),'resolved':len(out),'unresolved':len(skip),'examples':skip[:8]},ensure_ascii=False))
