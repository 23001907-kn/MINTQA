import json,requests
from pathlib import Path
p=Path('data/week34');users=set()
for f in p.glob('page_*.json'):
 j=json.loads(f.read_text(encoding='utf-8'))
 for x in j.get('query',{}).get('pages',[]):
  for rev in x.get('revisions',[]):
   if rev.get('user'):users.add(rev['user'])
users=sorted(users)
for start in range(0,len(users),50):
 try:
  r=requests.get('https://vi.wikipedia.org/w/api.php',params={'action':'query','list':'users','ususers':'|'.join(users[start:start+50]),'usprop':'groups','format':'json','formatversion':2},headers={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'},timeout=30);r.raise_for_status();j=r.json()
 except Exception as e:j={'_error':str(e)}
 (p/f'usergroups_{start//50:02}.json').write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 print('users',start+50,flush=True)
