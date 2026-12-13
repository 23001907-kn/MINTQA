import argparse,datetime,json,pathlib,sys,time,urllib.parse,urllib.request,urllib.error
P=pathlib.Path('data/week5/runs/prompt09a_20261209/api_fetch/logs.jsonl')
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
 out=pathlib.Path(args.output);out.mkdir(exist_ok=False,parents=True)
 logs=[json.loads(s) for s in P.read_text(encoding='utf8').splitlines()]
 ids=list(dict.fromkeys(x['pageid'] for x in logs if x.get('pageid')))
 attempts=[]; pages=[]; start=datetime.datetime.now(datetime.timezone.utc)
 for i in range(0,len(ids),20):
  params={'action':'query','prop':'extracts|pageprops|info','pageids':'|'.join(map(str,ids[i:i+20])),'exintro':'1','explaintext':'1','exchars':'1200','exlimit':'max','format':'json','formatversion':'2'}
  url='https://vi.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
  req=urllib.request.Request(url,headers={'User-Agent':'MINTQA-VI-Research/0.1 (Vietnamese benchmark audit)'})
  try:
   with urllib.request.urlopen(req,timeout=25) as r: status=r.status; obj=json.loads(r.read().decode('utf8'))
   if 'error' in obj: raise ValueError(str(obj['error']))
   batch=obj.get('query',{}).get('pages',[])
   pages.extend(batch);attempts.append({'batch':i//20+1,'status':status,'requested':len(ids[i:i+20]),'returned':len(batch),'url':url,'error':None})
  except (urllib.error.URLError,ValueError,OSError,TimeoutError) as e:
   attempts.append({'batch':i//20+1,'status':getattr(e,'code',None),'requested':len(ids[i:i+20]),'returned':0,'url':url,'error':str(e)})
 with (out/'pages.jsonl').open('x',encoding='utf8',newline='\n') as f:
  for x in pages:f.write(json.dumps(x,ensure_ascii=False)+'\n')
 with (out/'requests.jsonl').open('x',encoding='utf8',newline='\n') as f:
  for x in attempts:f.write(json.dumps(x,ensure_ascii=False)+'\n')
 end=datetime.datetime.now(datetime.timezone.utc)
 stats={'started_utc':start.isoformat(),'ended_utc':end.isoformat(),'wall_seconds':(end-start).total_seconds(),'requests':len(attempts),'pages_requested':len(ids),'pages_received':len(pages),'failed_requests':sum(x['error'] is not None for x in attempts),'note':'Extracts are current article metadata, not independent event evidence or T1 revisions.'}
 (out/'statistics.json').write_text(json.dumps(stats,indent=2),encoding='utf8');print(json.dumps(stats))
if __name__=='__main__':main()

