import csv
from collections import Counter
from pathlib import Path
p=Path('data/week5/work')
def load(n):
 with (p/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
r=load('source1_origin_candidates.csv'); u=load('source1_origin_unresolved.csv'); c=load('source1_clauses.csv')
keys=[x['fact_id'] for x in r]; duplicate=sum(n-1 for n in Counter(keys).values() if n>1)
covered={(x['fact_id'].split('-')[1],str(int(x['fact_id'].split('-')[2]))) for x in r}
unresolved={(x['resolution'],x['clause']) for x in u}; expected={(x['resolution'],x['clause']) for x in c}
assert len(keys)==len(set(keys)) and covered.isdisjoint(unresolved) and covered|unresolved==expected
assert all(x['check_result']=='not_checked' for x in r)
print('facts',len(r),'clauses covered',len(covered),'unresolved clauses',len(unresolved),'duplicate IDs',duplicate,'verified',0)
print('unresolved reasons',dict(Counter(x['reason'] for x in u)))
