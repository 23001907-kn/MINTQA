import csv,json,collections
from pathlib import Path
p=Path('data/week34_vietnam');files=list((p/'t1_pageviews').glob('*.json'));r={x['qid']:x for x in csv.DictReader((p/'popularity_1000.csv').open(encoding='utf-8-sig'))};out=[]
for f in files:
 j=json.loads(f.read_text(encoding='utf8'));q=j['qid'];lang=j['lang'];rep=j['response'];items=rep.get('items',[]);months=sorted({x.get('timestamp','')[:6] for x in items});expected={f'2024{i:02}' for i in range(1,13)};current=r[q]
 out.append({'qid':q,'language':lang,'title_at_t1':j['title_t1'],'title_current':j['current_title'],'observed_views_old_title_2024':sum(x['views'] for x in items) if items else None,'months_returned':len(months),'months_complete':set(months)==expected,'current_title_complete_value':current[lang+'_views_2024'],'status':'historical_title_only_not_combined' if items else 'no_usable_response'})
if out:
 with (p/'historical_title_views_working.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
print('historical titles',len(out),'full_12_months',sum(x['months_complete'] for x in out),'missing_current_title_and_historical_full',sum(x['months_complete'] and not x['current_title_complete_value'] for x in out))
