import json,collections,unicodedata,re
from pathlib import Path
a=[json.loads(x) for x in Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
def norm(s):return ' '.join(unicodedata.normalize('NFC',str(s or '')).casefold().split())
g=collections.defaultdict(list)
for x in a:
 key=tuple(norm(x.get(k)) for k in ('relation','label','subject','object','old_value'))
 g[key].append(x)
d=[v for v in g.values() if len(v)>1]
print('groups',len(d),'extra',sum(len(v)-1 for v in d))
for v in d[:12]:print([(x['fact_id'],x['subject'],x['object'],x['doc_url']) for x in v])
