import json,csv,random,urllib.parse
from pathlib import Path
from collections import Counter
p=Path('data/week34_vietnam');randomizer=random.Random(42)
target={'people':233,'places':233,'organizations':233,'works':232,'events':69}
rows=[];seen=set()
for domain,count in target.items():
 j=json.loads((p/(domain+'.json')).read_text(encoding='utf-8'))
 items=j.get('results',{}).get('bindings',[])
 items=sorted(items,key=lambda x:x['item']['value'])
 randomizer.shuffle(items)
 selected=0
 for x in items:
  qid=x['item']['value'].rsplit('/',1)[-1]
  if qid in seen:continue
  url=x['article']['value'];title=urllib.parse.unquote(url.rsplit('/',1)[-1]).replace('_',' ')
  rows.append({'qid':qid,'title_viwiki':title,'group':domain,'viwiki_url':url,'wikidata_url':'https://www.wikidata.org/wiki/'+qid,'selection_basis': {'people':'P31=Q5; P27=Q881','places':'P17=Q881; P31 in places types','organizations':'P17=Q881; P31 in organization types','works':'P495=Q881; P31 in work types','events':'P17=Q881; P31 in event types'}[domain],'review_status':'candidate_unverified','t1_existence':'not_checked'})
  seen.add(qid);selected+=1
  if selected>=count:break
with (p/'sample_1000.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('total',len(rows),'groups',dict(Counter(x['group'] for x in rows)))
print('first',[(x['title_viwiki'],x['qid']) for x in rows[:5]])
