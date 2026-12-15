import datetime,json,pathlib,requests,time
P=pathlib.Path('data/week5/final_three_tasks_20261211');probe=json.loads((P/'bot_targeted_responses.json').read_text(encoding='utf8'));sel=[x for x in probe if x.get('conservative_cleaned_length',99999)<1500][:2];s=requests.Session();s.headers['User-Agent']='MINTQA-VI-research/1.0';out=[]
def req(url,params):
 r=s.get(url,params=params,timeout=18);rec={'url':r.url,'status':r.status_code,'retry_after':r.headers.get('Retry-After'),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'response_text':r.text};time.sleep(1.2);return rec
for x in sel:
 z={'qid':x['qid'],'pageid':x['pageid'],'records':[]}
 try:
  a=req('https://vi.wikipedia.org/w/api.php',{'action':'query','format':'json','formatversion':2,'prop':'revisions','pageids':x['pageid'],'rvdir':'newer','rvlimit':1,'rvprop':'ids|timestamp|user'});z['records'].append(a)
  if a['status']!=200:out.append(z);break
  u=json.loads(a['response_text'])['query']['pages'][0]['revisions'][0].get('user')
  if u:
   b=req('https://vi.wikipedia.org/w/api.php',{'action':'query','format':'json','formatversion':2,'list':'users','ususers':u,'usprop':'groups'});z['records'].append(b)
   if b['status']==200:
    c=req('https://meta.wikimedia.org/w/api.php',{'action':'query','format':'json','formatversion':2,'meta':'globaluserinfo','guiuser':u,'guiprop':'groups'});z['records'].append(c)
  z['limitation']='Current group membership does not establish historical membership; username is not proof.'
 except Exception as e:z['error']=str(e)
 out.append(z)
(P/'bot_creator_probe.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['qid'],[y['status'] for y in x['records']]) for x in out])