import json,csv,statistics
from pathlib import Path
from collections import Counter
from scipy.stats import spearmanr
p=Path('data/week34');sample={};wd={};users={};meta={}
for f in sorted(p.glob('random_*.json')):
 for x in json.loads(f.read_text(encoding='utf8')).get('query',{}).get('random',[]):sample.setdefault(x['id'],x)
sample=dict(list(sample.items())[:1000])
for f in p.glob('batch_*.json'):
 for x in json.loads(f.read_text(encoding='utf8')).get('query',{}).get('pages',[]):meta[x['pageid']]=x
for f in p.glob('wd_*.json'):
 for q,x in json.loads(f.read_text(encoding='utf8')).get('entities',{}).items():
  if 'sitelinks' in x:wd[q]=len(x['sitelinks'])
for f in p.glob('usergroups_*.json'):
 for x in json.loads(f.read_text(encoding='utf8')).get('query',{}).get('users',[]):users[x['name']]='bot' in x.get('groups',[])
rows=[]
for pid,a in sample.items():
 m=meta.get(pid,{});mf=p/f'page_{pid}.json';vf=p/f'views_{pid}.json'
 j=json.loads(mf.read_text(encoding='utf8')) if mf.exists() else {}
 pg=(j.get('query',{}).get('pages') or [{}])[0];rev=(pg.get('revisions') or [{}])[0]
 if not m:m=pg
 q=m.get('pageprops',{}).get('wikibase_item');v=json.loads(vf.read_text(encoding='utf8')) if vf.exists() else {};items=v.get('items',[])
 months={x.get('timestamp','')[:6] for x in items};expected={f'2024{i:02}' for i in range(1,13)}
 row={'pageid':pid,'title':a['title'],'qid':q,'length_current':m.get('length'),'disambiguation': 'disambiguation' in m.get('pageprops',{}),'created':rev.get('timestamp'),'creator':rev.get('user'),'bot_current_group':users.get(rev.get('user')),'vi_views_2024':sum(x['views'] for x in items) if months==expected else None,'views_months':len(months),'sitelinks_current':wd.get(q)};rows.append(row)
with (p/'survey.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
pairs=[x for x in rows if x['vi_views_2024'] is not None and x['sitelinks_current'] is not None and x['created'] and x['created']<'2024-12-31T17:00:00Z']
bot=[x for x in rows if x['bot_current_group'] is not None]; stubs=[x for x in bot if x['length_current'] is not None and x['length_current']<1000]
summary={'sample':len(rows),'metadata':sum(x['length_current'] is not None for x in rows),'revision':sum(x['created'] is not None for x in rows),'views_full_12_months':sum(x['vi_views_2024'] is not None for x in rows),'sitelinks':sum(x['sitelinks_current'] is not None for x in rows),'disambiguation':sum(x['disambiguation'] for x in rows),'created_after_t1':sum(x['created'] is not None and x['created']>='2024-12-31T17:00:00Z' for x in rows),'bot_known':len(bot),'bot_count':sum(bool(x['bot_current_group']) for x in bot),'bot_and_stub_under_1000_bytes':sum(bool(x['bot_current_group']) for x in stubs),'bot_and_stub_denominator':len(stubs),'spearman_pairs':len(pairs),'spearman_views_sitelinks':float(spearmanr([x['vi_views_2024'] for x in pairs],[x['sitelinks_current'] for x in pairs]).statistic) if len(pairs)>2 else None}
(p/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))

