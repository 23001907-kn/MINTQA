import collections,csv,json,pathlib
P=pathlib.Path('data/week5');OUT=P/'runs/priority_pivot_20261211';files=[];global_ids=set()
for f in sorted(P.rglob('*')):
 if not f.is_file() or f.suffix.lower() not in ('.csv','.jsonl') or OUT in f.parents:continue
 n=0;labels=collections.Counter();ids=set();err=None
 try:
  with f.open(encoding='utf-8-sig',newline='') as stream:
   gen=csv.DictReader(stream) if f.suffix.lower()=='.csv' else (json.loads(line) for line in stream if line.strip())
   for row in gen:
    n+=1
    if not isinstance(row,dict):continue
    obj=row.get('fact',row)
    if not isinstance(obj,dict):continue
    lab=str(obj.get('label') or obj.get('temporal_label') or '').strip().casefold()
    if lab in ('updated','updated_candidate','u'):
     labels[lab]+=1
     if obj.get('fact_id'):ids.add(obj['fact_id']);global_ids.add(obj['fact_id'])
 except Exception as ex:err=type(ex).__name__+': '+str(ex)[:150]
 files.append({'path':str(f),'rows_scanned':n,'updated_label_rows':sum(labels.values()),'updated_fact_ids':len(ids),'parse_error':err})
out={'scanned_files':len(files),'scanned_bytes':sum(pathlib.Path(x['path']).stat().st_size for x in files),'files_with_errors':sum(bool(x['parse_error']) for x in files),'distinct_observed_updated_ids_across_versions':len(global_ids),'warning':'Repeated runs and unproven triples not consolidated as eligible facts; unlabeled and review-only rows are not captured by this label scan.','files':files}
(OUT/'source_scan_inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print({k:v for k,v in out.items() if k!='files'});print('errors',[(x['path'],x['parse_error']) for x in files if x['parse_error']][:8])