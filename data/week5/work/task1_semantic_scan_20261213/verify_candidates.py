import json,re,unicodedata,collections
from pathlib import Path
f=[json.loads(x) for x in Path('data/week5/work/task1_semantic_scan_20261213/baseline_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
n=[json.loads(x) for x in Path('data/week5/work/task1_semantic_scan_20261213/new_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
def normalize(s):
 s=re.sub(r'\s*\([^)]*\)','',s or '')
 s=unicodedata.normalize('NFD',s.casefold());return ' '.join(''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d').split())
g=collections.defaultdict(list)
for x in f:
 if x['relation']=='hình thành từ':g[(normalize(x['subject']),normalize(x['object']))].append(x['fact_id'])
hits=[(x['fact_id'],g[(normalize(x['subject']),normalize(x['object']))]) for x in n if g[(normalize(x['subject']),normalize(x['object']))]]
print('candidate collisions after removing local qualifiers and accents',len(hits),hits)
