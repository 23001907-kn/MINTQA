import csv,json
from pathlib import Path
from scipy.stats import spearmanr
p=Path('data/week34_vietnam');raw=p/'popularity_raw';sample=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')));entities={}
for f in sorted(raw.glob('entities_*.json')):entities.update(json.loads(f.read_text(encoding='utf-8')).get('entities',{}))
fact_path=p/'fact_pop_20261101.csv'
facts={x['subject_qid']:x for x in csv.DictReader(fact_path.open(encoding='utf-8-sig'))} if fact_path.exists() else {}
def read(f):return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
def view(q,lang):
 j=read(raw/f'{lang}views_{q}.json');items=j.get('items',[]);m={x.get('timestamp','')[:6] for x in items};expected={f'2024{i:02}' for i in range(1,13)}
 return (sum(x['views'] for x in items),len(m),'complete') if m==expected else (None,len(m),'missing_sitelink' if j.get('_missing_sitelink') else 'incomplete_or_error')
rows=[]
for x in sample:
 q=x['qid'];e=entities.get(q,{});links=e.get('sitelinks');v,vm,vs=view(q,'vi');en,em,es=view(q,'en');il=read(raw/f'inlinks_{q}.json');row=dict(x)
 vj=read(raw/f'viviews_{q}.json');ej=read(raw/f'enviews_{q}.json')
 def details(j):
  items=j.get('items',[])
  return (sum(t['views'] for t in items) if items else None, 'no_enwiki_sitelink' if j.get('_missing_sitelink') else ('http_404_zero_or_unloaded' if j.get('_http_status')==404 else ('api_error' if j.get('_error') else ('partial_months_zero_or_unloaded' if len(items)<12 else 'complete'))))
 vobs,vwhy=details(vj);eobs,ewhy=details(ej)
 row.update(vi_views_observed=vobs,vi_views_reason=vwhy,en_views_observed=eobs,en_views_reason=ewhy,vi_views_2024=v,vi_view_months=vm,vi_views_status=vs,en_views_2024=en,en_view_months=em,en_views_status=es,enwiki_title=(links or {}).get('enwiki',{}).get('title'),global_sitelinks_current=len(links) if links is not None else None,vi_inlinks_current=il.get('count') if il.get('complete') else None,vi_inlinks_lower_bound=il.get('count'),vi_inlinks_status='complete' if il.get('complete') else 'incomplete_or_pending',fact_pop=int(facts[q]['fact_pop']) if q in facts and facts[q].get('fact_pop','')!='' else None,fact_object_qid=facts.get(q,{}).get('object_qid',''),fact_property_id=facts.get(q,{}).get('property_id',''))
 rows.append(row)
with (p/'popularity_1000.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
summary={'sample':len(rows),'vi_views_2024_complete':sum(x['vi_views_status']=='complete' for x in rows),'en_views_2024_complete':sum(x['en_views_status']=='complete' for x in rows),'enwiki_sitelink_missing':sum(x['en_views_status']=='missing_sitelink' for x in rows),'sitelinks_current':sum(x['global_sitelinks_current'] is not None for x in rows),'vi_inlinks_current_complete':sum(x['vi_inlinks_status']=='complete' for x in rows),'fact_pop_computed':len(facts),'correlations':{}}
cols=(['fact_pop'] if facts else [])+['vi_views_2024','en_views_2024','global_sitelinks_current','vi_inlinks_current']
for i,a in enumerate(cols):
 for b in cols[i+1:]:
  z=[(x[a],x[b]) for x in rows if x[a] is not None and x[b] is not None]
  v=spearmanr([x[0] for x in z],[x[1] for x in z]).statistic if len(z)>2 else None
  summary['correlations'][a+'__'+b]={'n':len(z),'rho':round(float(v),4) if v is not None else None}
(p/'popularity_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
