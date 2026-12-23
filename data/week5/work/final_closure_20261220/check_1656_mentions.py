import json,re,pathlib,unicodedata
p=pathlib.Path('data/week5');r=[json.loads(s) for s in (p/'delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()];out=[]
for f in r:
 if f['fact_id'].startswith('S1-1656-') and '-origin-closure-' in f['fact_id']:
  name=re.sub(r'^(x\u00e3|ph\u01b0\u1eddng|th\u1ecb tr\u1ea5n)\s+','',f['object'].split(' (tr\u01b0\u1edbc')[0],flags=re.I);name=re.sub(r'\s*\([^)]*\)','',name);n=lambda x:re.sub(r'\s+',' ',unicodedata.normalize('NFC',x).casefold()).strip()
  if n(name) not in n(f['quote']):out.append((f['fact_id'],name))
print('missing names',out)
