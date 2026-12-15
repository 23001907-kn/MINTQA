import json,mwparserfromhell
from pathlib import Path
from mwparserfromhell.nodes import Wikilink,Template,Tag,ExternalLink,Heading,Comment
p=Path('data/week5/submission_qa_20261211/bot_targeted_responses.json')
x=next(x for x in json.loads(p.read_text(encoding='utf8')) if x['qid']=='Q10806985')
resp=json.loads(x['response_text']);page=resp['query']['pages'][0];rev=page['revisions'][0];raw=rev['slots']['main']['content']
code=mwparserfromhell.parse(raw)
for n in code.filter(recursive=True):
 if isinstance(n,(Template,Tag,ExternalLink,Heading,Comment)) or (isinstance(n,Wikilink) and str(n.title).lower().lstrip(':').startswith(('thể loại:','category:','tập tin:','file:','hình:','image:'))):
  try:code.remove(n,recursive=True)
  except ValueError:pass
plain=code.strip_code(normalize=True,collapse=True)
rights=Path('data/week34_vietnam/bot_survey/rights_4e07d2bdd26954e797a23fa38d2c4d3dd7fc6cc29b87759990ce2d648b198909.json')
creation=Path('data/week34_vietnam/bot_survey/page_Q10806985.json')
r=json.loads(rights.read_text(encoding='utf8')); first=json.loads(creation.read_text(encoding='utf8'))['query']['pages'][0]['revisions'][0]
assert x['status']==200 and first['user']==r['username']=='Cheers!-bot' and first['timestamp']=='2012-09-05T10:40:43Z'
assert rev['timestamp']<='2024-12-31T16:59:59Z' and len(plain)<1500
logs=r['responses'][0]['query']['logevents']
assert any(z['timestamp']=='2011-01-01T01:25:11Z' and 'bot' in z['params']['newgroups'] for z in logs)
assert any(z['timestamp']=='2023-03-19T16:28:31Z' and 'bot' in z['params']['oldgroups'] and 'bot' not in z['params']['newgroups'] for z in logs)
out={'qid':'Q10806985','title':page['title'],'pageid':page['pageid'],'result':'TRUE','plaintext_length':len(plain),'raw_wikitext_length':len(raw),'revision_id':rev['revid'],'timestamp':rev['timestamp'],'revision_url':x['url'],'revision_cache':str(p),'creator':first['user'],'creation_timestamp':first['timestamp'],'creation_cache':str(creation),'rights_cache':str(rights),'bot_granted':'2011-01-01T01:25:11Z','bot_removed':'2023-03-19T16:28:31Z','method':'mwparserfromhell removes templates, tags including ref, external links, headings, comments, category and file links; strip remaining links; whitespace retained'}
api=Path('data/week5/work/task3_t1_bot_individual_20261213/bot_creator_api_check.json')
a=json.loads(api.read_text(encoding='utf8')); firstrev=a[0]['response']['query']['pages'][0]['revisions'][0]
assert firstrev['revid']==8043347 and firstrev['parentid']==0 and firstrev['user']==first['user']
out.update(creation_revision_id=firstrev['revid'],creator_api_url=a[0]['url'],rights_api_url=a[1]['url'],bot_grant_log_id=1656862,bot_removal_log_id=37777707,api_response_file=str(api))
f=Path('data/week5/work/task3_t1_bot_individual_20261213/verified_true.json');f.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False))
