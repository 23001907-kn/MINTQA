import json,requests,time
from pathlib import Path
p=Path('data/week34'); ids=[]
for f in sorted(p.glob('metadata_*.json')):
 for x in json.loads(f.read_text(encoding='utf-8')).get('query',{}).get('pages',[]):
  q=x.get('pageprops',{}).get('wikibase_item')
  if q:ids.append(q)
for start in range(0,len(ids),50):
 try:
  r=requests.get('https://www.wikidata.org/w/api.php',params={'action':'wbgetentities','ids':'|'.join(ids[start:start+50]),'props':'sitelinks','format':'json'},headers={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'},timeout=30);r.raise_for_status();data=r.json()
 except Exception as e:data={'error':str(e)}
 (p/f'wd_{start//50:02}.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
 print('wikidata',start+50,flush=True)
