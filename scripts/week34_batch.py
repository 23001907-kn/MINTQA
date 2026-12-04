import requests,json
from pathlib import Path
p=Path('data/week34');h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'};ids=[]
for f in sorted(p.glob('random_*.json')):
 for x in json.loads(f.read_text(encoding='utf-8')).get('query',{}).get('random',[]):
  if x['id'] not in ids:ids.append(x['id'])
for start in range(0,1000,50):
 try:
  r=requests.get('https://vi.wikipedia.org/w/api.php',params={'action':'query','pageids':'|'.join(map(str,ids[start:start+50])),'prop':'info|pageprops','format':'json','formatversion':2},headers=h,timeout=30);r.raise_for_status();j=r.json()
 except Exception as e:j={'_error':str(e)}
 (p/f'batch_{start//50:02}.json').write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 print('batch',start+50,flush=True)
q=[]
for f in sorted(p.glob('batch_*.json')):
 for x in json.loads(f.read_text(encoding='utf-8')).get('query',{}).get('pages',[]):
  a=x.get('pageprops',{}).get('wikibase_item')
  if a:q.append(a)
for start in range(0,len(q),50):
 try:
  r=requests.get('https://www.wikidata.org/w/api.php',params={'action':'wbgetentities','ids':'|'.join(q[start:start+50]),'props':'sitelinks','format':'json'},headers=h,timeout=30);r.raise_for_status();j=r.json()
 except Exception as e:j={'_error':str(e)}
 (p/f'wd_{start//50:02}.json').write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 print('wd',start+50,flush=True)
