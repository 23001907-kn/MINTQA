import json,re,unicodedata
f=[json.loads(s) for s in open('data/week5/delivery_current/candidate_facts_20_fields.jsonl',encoding='utf8')];a={i:z for z in map(json.loads,open('data/week5/work/sprint06_20261218/automated_clause_reconciliation.jsonl',encoding='utf8')) for i in z['origin_ids']};norm=lambda s:re.sub(r'[^\w]','',unicodedata.normalize('NFC',s or '').casefold());r=[]
for x in f:
 q=a.get(x['fact_id']);obj=re.sub(r'\s*\((?:trước sắp xếp|huyện|thành phố|thị xã).*$', '', x['object'] or '',flags=re.I)
 if q and x['label_source'] is None and norm(x['quote'])==norm(q['source_quote']) and norm(obj) not in norm(q['source_quote']):r.append((x['object'],q['source_quote']))
print(*r[:4],sep='\n')
