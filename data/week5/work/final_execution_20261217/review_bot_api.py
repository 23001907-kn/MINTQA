import json,pathlib,collections,hashlib
import mwparserfromhell
from mwparserfromhell.nodes import Wikilink,Template,Tag,ExternalLink,Heading,Comment
root=pathlib.Path('data/week5/work/final_execution_20261217/bot_cache')
pop=pathlib.Path('data/week5/delivery_current/popularity_results.jsonl')
rows=[json.loads(x) for x in pop.open(encoding='utf8')]
reviews=[]
for f in sorted(root.glob('Q*.json')):
 d=json.loads(f.read_text(encoding='utf8')); subject=d['subjects'][0]
 rec={'subject':subject,'api_url':d['url'],'raw_response':str(f),'result':'UNKNOWN'}
 try:
  assert d['status']==200
  pages=d['response']['query']['pages']; assert len(pages)==1
  p=pages[0]; assert p['ns']==0 and p['title']==subject['title']
  rev=p['revisions'][0]; assert rev['timestamp']<='2024-12-31T16:59:59Z'
  raw=rev['slots']['main']['content']
  code=mwparserfromhell.parse(raw)
  for n in code.filter(recursive=True):
   if isinstance(n,(Template,Tag,ExternalLink,Heading,Comment)) or (isinstance(n,Wikilink) and str(n.title).lower().lstrip(':').startswith(('thể loại:','category:','tập tin:','file:','hình:','image:'))):
    try:code.remove(n,recursive=True)
    except ValueError:pass
  prose=code.strip_code(normalize=True,collapse=True)
  rec.update(pageid=p['pageid'],revision_id=rev['revid'],timestamp=rev['timestamp'],conservative_characters=len(prose),result='FALSE_LONG_TEXT' if len(prose)>=1500 else 'UNKNOWN')
 except (AssertionError,KeyError,IndexError,TypeError) as e:rec['reason']=repr(e)
 reviews.append(rec)
mapping={r['subject']['qid']:r for r in reviews if r['result']=='FALSE_LONG_TEXT'}
changes=[]
for r in rows:
 if r['subject_qid'] not in mapping or r['bot_stub']!='unknown':continue
 e=mapping[r['subject_qid']]
 r['bot_stub']='false';r['bot_stub_missing_reason']=None
 r['bot_stub_evidence']={'reason':'Conservatively extracted historical prose is >=1500 characters, excluding the <1500 stub condition; creator status not inferred.','conservative_cleaned_length':e['conservative_characters'],'revision_id':e['revision_id'],'timestamp':e['timestamp'],'pageid':e['pageid'],'url':e['api_url'],'raw_response':e['raw_response'],'method':'remove templates, tags, refs, external links, headings, comments and category/file links; strip wikilink markup'}
 if isinstance(r.get('missing_reasons'),dict):r['missing_reasons'].pop('bot_stub',None)
 changes.append(r['fact_id'])
(pathlib.Path('data/week5/work/final_execution_20261217')/'api_reviews.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2),encoding='utf8')
with (pathlib.Path('data/week5/work/final_execution_20261217')/'popularity_staged.jsonl').open('w',encoding='utf8',newline='\n') as f:
 for r in rows:f.write(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n')
subjects={r['subject_qid']:r['bot_stub'] for r in rows}
print('reviewed',len(reviews),'new false subjects',len(mapping),'fact rows changed',len(changes),'subjects',collections.Counter(subjects.values()))


