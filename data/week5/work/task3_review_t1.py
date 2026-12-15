import json,collections
from pathlib import Path
import mwparserfromhell
from mwparserfromhell.nodes import Wikilink,Template,Tag,ExternalLink,Heading,Comment
P=Path('data/week5'); src=P/'work/task3_t1_bot_individual_20261213'; results=[]
for f in sorted(list(src.glob('batch_*.json'))+list(src.glob('serial_*.json'))):
 d=json.loads(f.read_text(encoding='utf8'))
 if d.get('status')!=200 or not isinstance(d.get('response'),dict) or 'query' not in d['response']:continue
 subject=d['subjects'][0]; pages=d['response']['query']['pages']
 if len(pages)!=1:continue
 p=pages[0]; rec={'subject':subject,'pageid':p.get('pageid'),'title':p.get('title'),'batch':str(f),'url':d['url']}
 try:
  rev=p['revisions'][0];raw=rev['slots']['main']['content']
  assert rev['timestamp']<='2024-12-31T16:59:59Z'
  assert p['title']==subject['title'] and p['ns']==0
  code=mwparserfromhell.parse(raw)
  for n in code.filter(recursive=True):
   if isinstance(n,(Template,Tag,ExternalLink,Heading,Comment)) or (isinstance(n,Wikilink) and str(n.title).lower().lstrip(':').startswith(('thể loại:','category:','tập tin:','file:','hình:','image:'))):
    try:code.remove(n,recursive=True)
    except ValueError:pass
  prose=code.strip_code(normalize=True,collapse=True)
  rec.update(revision_id=rev['revid'],timestamp=rev['timestamp'],conservative_characters=len(prose),result='FALSE_LONG_TEXT' if len(prose)>=3000 else 'UNKNOWN')
 except (AssertionError,KeyError,IndexError,TypeError) as e:rec.update(result='UNKNOWN',reason=repr(e))
 results.append(rec)
(src/'verified_review.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print('valid API revisions',len(results),collections.Counter(x['result'] for x in results))
for x in results:print(x['subject']['qid'],x['title'],x.get('conservative_characters'),x['result'])
