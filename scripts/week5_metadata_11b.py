import json,pathlib,requests,time,datetime
P=pathlib.Path('data/week5/runs/prompt11b_20261209'); S=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl')
rows=[json.loads(x) for x in S.read_text(encoding='utf8').splitlines()]; ids=sorted({x['object_qid'] for x in rows if not x['object_independently_checked']})
s=requests.Session();s.headers['User-Agent']='MINTQA-VI-Research/1.0 (academic research; requests limited)'
for i in range(0,len(ids),50):
 path=P/('entities_%02d.json'%(i//50));status=P/('request_%02d.json'%(i//50))
 if path.exists() or status.exists():continue
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();params={'action':'wbgetentities','ids':'|'.join(ids[i:i+50]),'props':'labels|aliases|sitelinks|claims','languages':'vi','format':'json','formatversion':2}
 try:
  r=s.get('https://www.wikidata.org/w/api.php',params=params,timeout=40);status.write_text(json.dumps({'time_utc':now,'url':r.url,'http_status':r.status_code,'retry_after':r.headers.get('Retry-After')},ensure_ascii=False,indent=2),encoding='utf8')
  if r.status_code!=200: print('STOP',r.status_code,flush=True);break
  data=r.json();path.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8');print('batch',i//50,'entities',len(data.get('entities',{})),flush=True)
 except Exception as e:
  status.write_text(json.dumps({'time_utc':now,'error':str(e),'ids':ids[i:i+50]},ensure_ascii=False,indent=2),encoding='utf8');print('STOP',str(e),flush=True);break
 time.sleep(1)
