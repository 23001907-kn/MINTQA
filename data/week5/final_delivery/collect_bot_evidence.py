import requests,json,pathlib,datetime,time,collections,hashlib
D=pathlib.Path('data/week5/final_delivery');O=D/'bot_evidence';O.mkdir(exist_ok=True)
sample=[json.loads(x) for x in (D/'popularity_results.jsonl').read_text(encoding='utf8').splitlines()]; qids=sorted({x['subject_qid'] for x in sample}); source=pathlib.Path('data/week34_vietnam/t1_audit'); pageids={}; errors=[]
for q in qids:
 p=source/('vi_'+q+'.json')
 try:
  x=json.loads(p.read_text(encoding='utf8')); page=x['query']['pages'][0];pid=page['pageid'];assert isinstance(pid,int) and pid>0;pageids.setdefault(pid,[]).append(q)
 except Exception as e:errors.append({'qid':q,'stage':'cached_pageid','error':str(e)})
s=requests.Session();s.headers.update({'User-Agent':'MINTQA-VI/1.0 (Vietnamese benchmark research; contact project maintainers)'})
def call(params,tag):
 try:
  r=s.get('https://vi.wikipedia.org/w/api.php',params={**params,'format':'json','formatversion':2},timeout=35);data=r.json() if r.ok else {}; result={'tag':tag,'status':r.status_code,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'url':r.url};
  if r.status_code==429: result['retry_after']=r.headers.get('Retry-After'); errors.append(result);return None
  if not r.ok or 'error' in data:errors.append({**result,'error':data.get('error')});return None
  path=O/(tag+'.json');path.write_text(json.dumps({'request':result,'response':data},ensure_ascii=False),encoding='utf8');return data
 except Exception as ex:errors.append({'tag':tag,'error':str(ex)});return None
pids=list(pageids);records={}
for ix in range(0,len(pids),35):
 ids=pids[ix:ix+35]; base={'action':'query','prop':'revisions','pageids':'|'.join(map(str,ids)),'rvlimit':1}
 for phase in ['creation','t1']:
  opts={'rvdir':'newer','rvprop':'ids|timestamp|user'} if phase=='creation' else {'rvstart':'2024-12-31T16:59:59Z','rvprop':'ids|timestamp|content','rvslots':'main'}
  data=call({**base,**opts},f'{phase}_{ix//35:03}')
  if data:
   for p in data.get('query',{}).get('pages',[]):
    pid=p.get('pageid');r=records.setdefault(pid,{'pageid':pid,'qids':pageids.get(pid,[]),'title':p.get('title')});revs=p.get('revisions',[]);r[phase]=revs[0] if revs else None
  if errors and errors[-1].get('status')==429: break
 if errors and errors[-1].get('status')==429:break
print('fetched pages',len(records),'errors',len(errors),flush=True)
users=sorted({r['creation'].get('user') for r in records.values() if r.get('creation') and r['creation'].get('user')}); local={}
for ix in range(0,len(users),40):
 group=users[ix:ix+40];data=call({'action':'query','list':'users','ususers':'|'.join(group),'usprop':'groups'},f'local_users_{ix//40:03}')
 if data:
  for u in data['query'].get('users',[]):local[u['name']]=u
 if errors and errors[-1].get('status')==429:break
# Global-group check is bounded; any unchecked account remains unknown.
global_users={}
for ix,name in enumerate(users[:50]):
 data=call({'action':'query','meta':'globaluserinfo','guiuser':name,'guiprop':'groups'},f'global_user_{ix:03}')
 if data:global_users[name]=data.get('query',{}).get('globaluserinfo')
 if errors and errors[-1].get('status')==429:break
from src.week5_popularity_11c import clean
for r in records.values():
 rev=r.pop('t1',None);c=r.get('creation');username=c.get('user') if c else None;u=local.get(username,{});g=global_users.get(username);content=rev.get('slots',{}).get('main',{}).get('content') if rev else None
 r['t1_revision_id']=rev.get('revid') if rev else None;r['t1_timestamp']=rev.get('timestamp') if rev else None
 r['t1_clean_length_approx']=len(clean(content)[0]) if isinstance(content,str) else None;r['length_method']='11c cleaner approximate; not established exact plain-text character count';r['local_groups_current']=u.get('groups');r['global_groups_current']=g.get('groups') if isinstance(g,dict) else None;r['global_check_performed']=username in global_users;r['bot_stub']='unknown';r['reason']='current bot-group status does not establish membership at creation; cleaner length approximate; missing checks or content also possible';r['revision_source']='bot_evidence/t1_NNN.json';r['creator_source']='bot_evidence/creation_NNN.json'
with (D/'bot_entity_evidence.jsonl').open('w',encoding='utf8',newline='\n') as f:
 for r in sorted(records.values(),key=lambda x:x['pageid']):f.write(json.dumps(r,ensure_ascii=False)+'\n')
summary={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'subjects':len(qids),'pageids_resolved':len(pids),'page_records':len(records),'creator_users':len(users),'local_users_checked':len(local),'global_users_checked':len(global_users),'t1_content_fetched':sum(r['t1_clean_length_approx'] is not None for r in records.values()),'local_current_bot':sum('bot' in (r['local_groups_current'] or []) for r in records.values()),'errors':errors,'interpretation':'No historical bot-group membership verification or exact plain-text length; no confirmed labels assigned.'}
(D/'bot_collection_status.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(summary,ensure_ascii=False,indent=2))