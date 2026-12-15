import json,collections
from pathlib import Path
rows=[json.loads(x) for x in Path('data/week5/delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
u={r['subject_qid']:r for r in rows}; stats=collections.Counter()
for q,r in u.items():
 try:
  data=json.loads(Path('data/week34_vietnam/t1_audit/wd_'+q+'.json').read_text(encoding='utf8'))
  rev=data['query']['pages'][0]['revisions'][0]
  ent=json.loads(rev['slots']['main']['content'])
  title=ent.get('sitelinks',{}).get('viwiki',{}).get('title')
  stats['same' if title==r.get('subject_viwiki') else 'different_or_missing']+=1
 except Exception:stats['cache_missing']+=1
print(len(u),stats)
