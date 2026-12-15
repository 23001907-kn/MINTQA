import json,collections,re,hashlib
from pathlib import Path
import mwparserfromhell
from mwparserfromhell.nodes import Wikilink,Template,Tag,ExternalLink,Heading
P=Path('data/week5/delivery_current/popularity_results.jsonl')
cache=Path('data/week34_vietnam/week34_b_vi_t1_revision_working.json')
out=Path('data/week5/work/task3_cached_bot_20261213');out.mkdir(parents=True,exist_ok=True)
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]
data=json.loads(cache.read_text(encoding='utf8')); sub={r['subject_qid']:r for r in rows}
results=[]
for q in sorted(set(data)&set(sub)):
 r=sub[q]; entry=data[q]; rev=entry.get('revision') or {}; text=rev.get('slots',{}).get('main',{}).get('content')
 rec={'qid':q,'title':entry.get('title'),'expected_title':r.get('subject_viwiki'),'revision_id':rev.get('revid'),'timestamp':rev.get('timestamp'),'old':r.get('bot_stub')}
 if not isinstance(text,str) or not rev.get('timestamp') or rev['timestamp']>'2024-12-31T16:59:59Z' or entry.get('title')!=r.get('subject_viwiki'):
  rec['result']='UNRESOLVED_INPUT';results.append(rec);continue
 code=mwparserfromhell.parse(text)
 for node in code.filter(recursive=True):
  if isinstance(node,(Template,Tag,ExternalLink,Heading)) or (isinstance(node,Wikilink) and str(node.title).lower().lstrip(':').startswith(('thể loại:','category:','tập tin:','file:','hình:','image:'))):
   try: code.remove(node,recursive=True)
   except ValueError: pass
 prose=code.strip_code(normalize=True,collapse=True)
 rec['conservative_characters']=len(prose);rec['raw_characters']=len(text)
 rec['result']='FALSE_LONG_TEXT' if len(prose)>=3000 else 'UNKNOWN'
 results.append(rec)
(out/'cached_bot_review.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('result',collections.Counter(x['result'] for x in results))
for x in results:
 if x['result']=='FALSE_LONG_TEXT':print(x['qid'],x['old'],x['conservative_characters'],x['title'])
