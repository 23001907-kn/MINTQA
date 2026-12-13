"""Extract explicitly listed unchanged localities as review records, not verified Updated facts."""
import json,re,pathlib,collections
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(s) for s in (P/'unchanged_units_summary_review.jsonl').read_text(encoding='utf8').splitlines()]
result=[];checks=[]
for x in rows:
 if x['declared_count'] is None:
  checks.append({'resolution':x['resolution'],'status':'NO_EXPLICIT_UNCHANGED_LIST_IN_SUMMARY','declared':None,'extracted':None});continue
 s=x['names_text'];chunks=re.split(r'\s*,\s*|\s+và\s+',s);kind=None;names=[]
 for c in chunks:
  c=c.strip();m=re.match(r'^(?:các\s+)?(xã|phường|thị trấn)\s+(.+)$',c,re.I)
  if m:kind=m.group(1).lower();name=m.group(2)
  else:name=c
  if not kind or not name:raise ValueError((x['resolution'],c))
  names.append({'resolution':x['resolution'],'article':1,'clause':x['summary_clause'],'locality_name':kind+' '+name,'gazette_pdf':x['official_gazette_file'],'source_text':x['source_text'],'status':'T1_PARENT_AND_IDENTITY_PENDING','t1_parent':None,'t2_parent':None,'scope_caveat':'An explicit unchanged-unit list is not, by itself, proof of a changed direct superior.'})
 valid=len(names)==x['declared_count'];checks.append({'resolution':x['resolution'],'status':'COUNT_MATCH_REVIEW' if valid else 'COUNT_MISMATCH','declared':x['declared_count'],'extracted':len(names)})
 for n in names:n['list_count_check']=valid
 result.extend(names)
(P/'unchanged_unit_names_review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in result),encoding='utf8')
(P/'unchanged_unit_names_check.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'total':len(result),'resolutions_with_list':sum(c['declared'] is not None for c in checks),'count_matches':sum(c['status']=='COUNT_MATCH_REVIEW' for c in checks),'mismatches':[c for c in checks if c['status']=='COUNT_MISMATCH']},ensure_ascii=False))