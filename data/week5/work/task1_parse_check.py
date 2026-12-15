import re,json,collections,sys,unicodedata
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from scripts.week5_source1_parser_experimental import parse,norm
P=Path('data/week5/work/task1_semantic_scan_20261213')
rows=[json.loads(x) for x in (P/'all_flags_scan.jsonl').read_text(encoding='utf8').splitlines()]
c=collections.Counter();examples=collections.defaultdict(list)
def n(x):
 x=norm(x).casefold().replace('hoà','hòa').replace('hoá','hóa').replace('thuỷ','thủy').replace('thuỵ','thụy')
 return x.rstrip(' .')
for r in rows:
 if r['scan_status']=='MATCHED_EXISTING':continue
 pred=parse(r['official_clause_text'])
 if pred is None:key='parser_declines'
 else:
  mt=[x for x in pred if n(x['object'])==n(r['object_candidate'])]
  if not mt:key='parser_name_mismatch'
  elif len(mt)>1:key='parser_multiple'
  elif mt[0]['scope']!=r['scope_candidate']:key='parser_scope_mismatch'
  else:key='parser_agrees_flag'
 c[key]+=1
 if len(examples[key])<4:examples[key].append((r['resolution'],r['clause'],r['subject_candidate'],r['object_candidate'],r['scope_candidate']))
print(c)
for k,v in examples.items():print(k,v)
