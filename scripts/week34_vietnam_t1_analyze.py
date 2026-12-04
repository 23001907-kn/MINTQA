import csv,json,collections
from pathlib import Path
p=Path('data/week34_vietnam');raw=p/'t1_audit';rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
allowed={'people':{'Q5'},'places':{'Q515','Q486972','Q6256','Q35657','Q618123','Q8502','Q82794','Q55488','Q532'},'organizations':{'Q43229','Q4830453','Q3918','Q875538','Q783794','Q163740','Q2385804','Q1248784'},'works':{'Q7725634','Q11424','Q571','Q13442814','Q482994','Q7366','Q47461344','Q386724'},'events':{'Q1656682','Q178561','Q198','Q40231','Q1190554','Q188055','Q15275719','Q21514353'}}
props={'people':'P27','places':'P17','organizations':'P17','works':'P495','events':'P17'}
def read(kind,q):
 f=raw/(kind+'_'+q+'.json');return json.loads(f.read_text(encoding='utf8')) if f.exists() else {'_pending':True}
def page(j):return (j.get('query',{}).get('pages') or [{}])[0]
def values(claims,pid):
 ans=set()
 for s in claims.get(pid,[]):
  if s.get('rank')=='deprecated':continue
  d=s.get('mainsnak',{}).get('datavalue',{})
  if d.get('type')=='wikibase-entityid':ans.add(d.get('value',{}).get('id'))
 return ans
out=[]
for x in rows:
 v=read('vi',x['qid']);w=read('wd',x['qid']);wp=page(w);vp=page(v);wr=(wp.get('revisions') or [{}])[0];vr=(vp.get('revisions') or [{}])[0];content=wr.get('slots',{}).get('main',{}).get('content');e={}
 if content:
  try:e=json.loads(content)
  except (ValueError,TypeError):pass
 claims=e.get('claims') or {}; sites=e.get('sitelinks') or {}; labels=e.get('labels') or {};qkind=bool(values(claims,'P31')&allowed[x['group']]);qvn='Q881' in values(claims,props[x['group']]);viwiki=sites.get('viwiki',{}).get('title'); label=labels.get('vi',{}).get('value');status='confirmed_snapshot_criteria' if e and e.get('id')==x['qid'] and qkind and qvn and (viwiki or label) else ('pending_or_error' if not e and (w.get('_pending') or w.get('_error')) else ('no_wd_revision_found' if not e else ('qid_mismatch' if e.get('id')!=x['qid'] else 'criteria_not_recorded')))
 out.append({'qid':x['qid'],'title_current':x['title_viwiki'],'group':x['group'],'wikidata_revision_t1':wr.get('revid'),'wikidata_timestamp_t1':wr.get('timestamp'),'type_matches_t1':qkind if e else None,'vietnam_claim_t1':qvn if e else None,'viwiki_title_wd_t1':viwiki,'vi_label_t1':label,'vi_revision_under_current_title':vr.get('revid'),'vi_timestamp_under_current_title':vr.get('timestamp'),'status':status,'wd_error':w.get('_error'),'vi_error':v.get('_error')})
with (p/'t1_audit_working.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
print('total',len(out),'status',dict(collections.Counter(x['status'] for x in out)),'vi_revision',sum(bool(x['vi_revision_under_current_title']) for x in out))
