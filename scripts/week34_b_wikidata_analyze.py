import json,csv,collections
from pathlib import Path
p=Path('data/week34_vietnam')
rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
P={'P131','P36','P1376','P6','P488','P169','P286','P35','P39','P19','P20','P50','P57','P161','P58','P276','P159','P137','P840','P361','P197','P17','P495','P27'}
def read(f):
 if not f.exists():return None,None
 try:
  j=json.loads(f.read_text(encoding='utf-8'));page=j['query']['pages'][0];r=(page.get('revisions') or [None])[0]
  if not r:return None,None
  return json.loads(r['slots']['main']['content']),r
 except (KeyError,ValueError,TypeError,IndexError):return None,None
def vals(e,pid):
 return [s for s in (e.get('claims',{}).get(pid,[]) if e and isinstance(e.get('claims'),dict) else []) if s.get('rank')!='deprecated' and s.get('mainsnak',{}).get('snaktype')=='value']
def value(s):
 d=s.get('mainsnak',{}).get('datavalue',{}).get('value')
 return json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def times(s):
 ans=[]
 for prop in ('P580','P585'):
  for q in s.get('qualifiers',{}).get(prop,[]):
   d=q.get('datavalue',{}).get('value',{})
   if isinstance(d,dict) and d.get('time'): ans.append((prop,d.get('time'),d.get('precision')))
 return ans
out=[];cnt=collections.Counter()
for row in rows:
 q=row['qid'];old,ro=read(p/'t1_audit'/('wd_'+q+'.json'));new,rn=read(p/'t2_b_work'/(q+'.json'))
 if not old or not new:cnt['missing_comparable_snapshots']+=1;continue
 cnt['comparable_entities']+=1
 for pid in P:
  a=vals(old,pid);b=vals(new,pid); oldv={value(s) for s in a};newv={value(s) for s in b}
  for s in b:
   if value(s) in oldv:continue
   date=times(s);dates=[v for prop,v,prec in date if prec is not None and prec>=9]
   years=[v[1:5] for v in dates if v.startswith('+') and len(v)>5]
   status='post_t1_date_candidate' if '2025' in years else ('dated_pre_t1_candidate_kgnew' if years and all(y<='2024' for y in years) else ('date_other_or_ambiguous' if years else 'date_missing_or_low_precision'))
   cnt[status]+=1
   out.append({'qid':q,'subject':row.get('title_viwiki',''),'property':pid,'value_json':value(s),'statement_id':s.get('id',''),'rank_t2':s.get('rank'),'qualifier_dates':json.dumps(date,ensure_ascii=False),'status':status,'t1_revid':ro['revid'],'t1_timestamp':ro['timestamp'],'t2_revid':rn['revid'],'t2_timestamp':rn['timestamp'],'previous_values_json':json.dumps(sorted(oldv),ensure_ascii=False),'wd_url':'https://www.wikidata.org/wiki/'+q})
 if len(out)%100==0:pass
out.sort(key=lambda x:(x['status'],x['qid'],x['property']))
with (p/'week34_b_wikidata_deltas_working.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['qid','subject','property','value_json','statement_id','rank_t2','qualifier_dates','status','t1_revid','t1_timestamp','t2_revid','t2_timestamp','previous_values_json','wd_url']);w.writeheader();w.writerows(out)
(p/'week34_b_wikidata_summary.json').write_text(json.dumps(dict(cnt),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(dict(cnt),ensure_ascii=False));print('delta rows',len(out))
