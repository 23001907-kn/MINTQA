import csv,json,math
from pathlib import Path
from scipy.stats import spearmanr
p=Path('data/week34_vietnam');entities=list(csv.DictReader((p/'popularity_1000.csv').open(encoding='utf-8-sig')));facts=list(csv.DictReader((p/'fact_pop_20261101.csv').open(encoding='utf-8-sig'))); fm={x['subject_qid']:x for x in facts};out=[]
for row in entities:
 f=fm.get(row['qid']);x=dict(row);x['fact_pop']=f['fact_pop'] if f else '';x['fact_property_id']=f['property_id'] if f else '';x['fact_object_qid']=f['object_qid'] if f else '';out.append(x)
with (p/'popularity_with_fact_pop_working.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
corr=[]
for group in ['all','people','places','organizations','works','events']:
 subset=out if group=='all' else [x for x in out if x['group']==group]
 for b in ['vi_views_2024','en_views_2024','global_sitelinks_current','vi_inlinks_current']:
  vals=[(int(x['fact_pop']),int(x[b])) for x in subset if x['fact_pop']!='' and x[b]!=''];z=spearmanr([t[0] for t in vals],[t[1] for t in vals]).statistic if len(vals)>2 else None
  corr.append({'group':group,'measure_a':'fact_pop','measure_b':b,'n':len(vals),'spearman':round(float(z),4) if z is not None and not math.isnan(z) else None})
with (p/'fact_pop_correlations_working.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=corr[0]);w.writeheader();w.writerows(corr)
print('entities',len(out),'facts',len(facts),'all correlations',corr[:4])
