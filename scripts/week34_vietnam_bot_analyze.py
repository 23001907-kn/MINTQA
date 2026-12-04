import csv,json,math,re,hashlib
from collections import Counter,defaultdict
from pathlib import Path
p=Path('data/week34_vietnam'); d=p/'bot_survey';sample=json.loads((d/'sample.json').read_text(encoding='utf8'));groups={}
for f in d.glob('users_*.json'):
 for u in json.loads(f.read_text(encoding='utf8')).get('query',{}).get('users',[]):
  if not u.get('missing') and not u.get('invalid'):groups[u['name']]='bot' in u.get('groups',[])
rows=[]
for x in sample:
 j=json.loads((d/('page_'+x['qid']+'.json')).read_text(encoding='utf8'));pg=(j.get('query',{}).get('pages') or [{}])[0];rev=(pg.get('revisions') or [{}])[0];name=rev.get('user');uid=rev.get('userid');flag=groups.get(name)
 if name is None:status='unknown_hidden_missing_or_error'
 elif uid==0:status='unknown_anonymous'
 elif flag is None:status='unknown_groups'
 elif flag:status='current_local_bot_flag'
 else:status='no_current_local_bot_flag'
 length=pg.get('length');hist_status='unknown'
 if name and uid not in (None,0):
  k=hashlib.sha256(name.encode('utf8')).hexdigest();f=d/('rights_'+k+'.json');jhist=json.loads(f.read_text(encoding='utf8')) if f.exists() else {};logs=[]
  for pglog in jhist.get('responses',[]):logs.extend(pglog.get('query',{}).get('logevents',[]))
  logs=sorted(logs,key=lambda z:z.get('timestamp',''))
  at=rev.get('timestamp');prev=[z for z in logs if at and z.get('timestamp','')<=at];later=[z for z in logs if at and z.get('timestamp','')>at]
  if prev:hist_status='bot_at_creation' if 'bot' in prev[-1].get('params',{}).get('newgroups',[]) else 'no_local_bot_evidence'
  elif later:hist_status='bot_at_creation' if 'bot' in later[0].get('params',{}).get('oldgroups',[]) else 'no_local_bot_evidence'
  elif jhist.get('complete') and flag is not None:hist_status='bot_at_creation' if flag else 'no_local_bot_evidence'
 rows.append({'qid':x['qid'],'title_viwiki':x['title_viwiki'],'group':x['group'],'page_id':pg.get('pageid'),'creator':name,'creator_id':uid,'earliest_revision':rev.get('timestamp'),'current_length_bytes':length,'creator_group_status':status,'creator_local_bot_at_creation':hist_status,'creator_name_bot_hint':bool(name and re.search('bot',name,re.I)),'short_under_1000_bytes':length is not None and length<1000,'current_bot_and_short':flag is True and length is not None and length<1000,'historical_bot_and_short_current':hist_status=='bot_at_creation' and length is not None and length<1000})
with (d/'bot_sample.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
weights={'people':233,'places':233,'organizations':233,'works':232,'events':69}; summary={'method':'stratified 40 per group, seed=42; local rights at earliest revision; current page length','total_sample':len(rows),'counts':dict(Counter(x['creator_group_status'] for x in rows)),'historical_counts':dict(Counter(x['creator_local_bot_at_creation'] for x in rows)),'strata':{}}
weighted=var=unknown_weight=0.0;historical_weighted=0.0;historical_unknown=0.0;historical_bot_short_weighted=0.0
for g,N in weights.items():
 v=[x for x in rows if x['group']==g];n=len(v);b=sum(x['creator_group_status']=='current_local_bot_flag' for x in v);u=sum(x['creator_group_status'].startswith('unknown') for x in v);short=sum(x['short_under_1000_bytes'] for x in v);both=sum(x['current_bot_and_short'] for x in v);W=N/1000;ph=b/n;weighted+=W*ph;unknown_weight+=W*u/n;hb=sum(x['creator_local_bot_at_creation']=='bot_at_creation' for x in v);hu=sum(x['creator_local_bot_at_creation']=='unknown' for x in v);historical_weighted+=W*hb/n;historical_unknown+=W*hu/n;hs=sum(x['historical_bot_and_short_current'] for x in v);historical_bot_short_weighted+=W*hs/n
 if n>1:var+=W*W*(1-n/N)*ph*(1-ph)/(n-1)
 summary['strata'][g]={'population':N,'sample':n,'bot_flag_count':b,'unknown_count':u,'short_count':short,'bot_and_short_count':both,'bot_at_creation_count':hb,'historical_unknown_count':hu,'bot_at_creation_and_short_now_count':hs}
summary.update(historical_weighted_bot_short_current_rate=historical_bot_short_weighted,historical_weighted_bot_rate=historical_weighted,historical_weighted_unknown_rate=historical_unknown,weighted_flagged_rate=weighted,weighted_unknown_rate=unknown_weight,approx_95_normal_interval=None,warning='Historical local rights logs are a proxy; global bots, missing or suppressed logs may be missed, anonymous users remain unknown; current length is not historical. No confidence interval calculated.')
(d/'bot_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
