import csv,json,requests,concurrent.futures,urllib.parse,time
from pathlib import Path
p=Path('data/week34_vietnam');src=p/'t1_audit';dest=p/'t1_pageviews';dest.mkdir(exist_ok=True);rows={x['qid']:x for x in csv.DictReader((p/'popularity_1000.csv').open(encoding='utf-8-sig'))};h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'};jobs=[]
for f in src.glob('wd_*.json'):
 j=json.loads(f.read_text(encoding='utf8'));pg=(j.get('query',{}).get('pages') or [{}])[0];r=(pg.get('revisions') or [{}])[0];content=r.get('slots',{}).get('main',{}).get('content')
 if not content:continue
 try:e=json.loads(content)
 except ValueError:continue
 q=e.get('id');row=rows.get(q)
 if not row:continue
 for lang in ('vi','en'):
  old=(e.get('sitelinks') or {}).get(lang+'wiki',{}).get('title');current=row['title_viwiki'] if lang=='vi' else row['enwiki_title']
  if old and old!=current:jobs.append((q,lang,old,current))
def task(x):
 q,lang,title,current=x;f=dest/(lang+'_'+q+'.json')
 if f.exists():return
 u='https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/'+lang+'.wikipedia/all-access/user/'+urllib.parse.quote(title.replace(' ','_'),safe='')+'/monthly/2024010100/2024123100'
 try:
  r=requests.get(u,headers=h,timeout=30);status=r.status_code;j=r.json() if status==200 else {'_http_status':status}
 except Exception as e:j={'_error':str(e)}
 f.write_text(json.dumps({'qid':q,'lang':lang,'title_t1':title,'current_title':current,'response':j},ensure_ascii=False),encoding='utf8')
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for i,_ in enumerate(ex.map(task,jobs),1):
  if i%10==0:print('historical_titles',i,flush=True)
print('candidate_titles',len(jobs),flush=True)
