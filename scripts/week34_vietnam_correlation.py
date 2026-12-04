import csv,json,math
from pathlib import Path
from scipy.stats import spearmanr
p=Path('data/week34_vietnam');rows=list(csv.DictReader((p/'popularity_1000.csv').open(encoding='utf-8-sig')))
cols=['vi_views_2024','en_views_2024','global_sitelinks_current','vi_inlinks_current'];out=[]
for group in ['all','people','places','organizations','works','events']:
 items=rows if group=='all' else [x for x in rows if x['group']==group]
 for i,a in enumerate(cols):
  for b in cols[i+1:]:
   z=[(int(x[a]),int(x[b])) for x in items if x[a]!='' and x[b]!=''];v=spearmanr([t[0] for t in z],[t[1] for t in z]).statistic if len(z)>=3 else None
   out.append({'group':group,'measure_a':a,'measure_b':b,'n':len(z),'spearman':round(float(v),4) if v is not None and not math.isnan(v) else None})
with (p/'correlation_stratified.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
print('wrote',len(out),'correlations')
