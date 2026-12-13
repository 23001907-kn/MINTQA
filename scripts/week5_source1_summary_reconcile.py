"""Reconcile summaries without unchanged lists against all creation clauses; no fact promotion."""
import json,re,collections,pathlib,hashlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2'); src=P/'gazette_clause_comparison_v3.jsonl'
groups=collections.defaultdict(list)
for line in src.read_text(encoding='utf8').splitlines():
 x=json.loads(line);groups[x['resolution']].append(x)
results=[]
for n,records in sorted(groups.items()):
 sums=[x for x in records if x['status']=='EXTRA_OFFICIAL_CLAUSE'];assert len(sums)==1
 s=sums[0];text=' '.join(s['official_clause_text'].split())
 if 'không thực hiện sắp xếp' in text:continue
 m=re.search(r'có\s+(\d+)\s+đơn vị hành chính cấp xã',text,re.I);assert m
 expected=int(m[1]);items=[];unknown=[]
 for x in records:
  if x['status']=='EXTRA_OFFICIAL_CLAUSE':continue
  t=' '.join((x.get('official_clause_text') or '').split())
  hit=re.search(r'thành\s+(xã|phường|đặc khu)\s+(?:mới\s+)?có\s+tên\s+gọi\s+là\s+(xã|phường|đặc khu)\s+([^.,;]+)',t,re.I)
  if not hit or hit[1].casefold()!=hit[2].casefold():unknown.append(x['clause']);continue
  items.append({'clause':x['clause'],'unit_type':hit[1].lower(),'name':hit[3].strip()})
 names={(i['unit_type'],i['name'].casefold()) for i in items}
 passed=len(items)==expected and len(names)==expected and not unknown
 results.append({'resolution':n,'summary_clause':s['clause'],'gazette_file':s['official_gazette_file'],'summary_text':text,'declared_total':expected,'creation_clauses':len(items),'distinct_typed_names':len(names),'special_districts':sum(i['unit_type']=='đặc khu' for i in items),'unknown_clauses':unknown,'creation_entities':items,'status':'COUNT_ACCOUNTED' if passed else 'REVIEW_REQUIRED','caveat':'Article-1 creation totals reconcile with the summary; not verification of predecessor triples, parent relation, Wikidata identity or complete source inventory.'})
assert len(results)==10
out=P/'summary_10_count_reconciliation.jsonl';out.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in results),encoding='utf8')
print(json.dumps({'resolutions':len(results),'count_accounted':sum(r['status']=='COUNT_ACCOUNTED' for r in results),'review':[r['resolution'] for r in results if r['status']!='COUNT_ACCOUNTED'],'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},ensure_ascii=False))