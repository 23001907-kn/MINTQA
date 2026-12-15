import json
from pathlib import Path
import mwparserfromhell
xs=json.loads(Path('data/week5/submission_qa_20261211/bot_targeted_responses.json').read_text(encoding='utf8'))
wanted={'Q10799504','Q10799054','Q10806985','Q10834109','Q7862068'}
for x in xs:
 if x['qid'] not in wanted:continue
 try:
  d=json.loads(x['response_text']); p=d['query']['pages'][0]; rev=p['revisions'][0]; raw=rev['slots']['main']['content']
  print(x['qid'],p['title'],rev['revid'],len(raw),len(mwparserfromhell.parse(raw).strip_code()),x['url'])
 except Exception as e:print('error',x['qid'],str(e))
