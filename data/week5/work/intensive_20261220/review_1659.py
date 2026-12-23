import json,pathlib,collections,re,unicodedata
p=pathlib.Path('data/week5');read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];f=read(p/'delivery_current/candidate_facts_20_fields.jsonl');a=[x for x in read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1659'];by=collections.defaultdict(list)
for x in f:
 if x['fact_id'].startswith('S1-1659-'):by[x['subject']].append(x)
print('clauses',len(a),'subjs',len(by)); print('clause statuses',collections.Counter(x['status'] for x in a));print('relations',collections.Counter(x['relation'] for v in by.values() for x in v))
for x in a:
 if x['status']!='NAME_COUNT_MATCH':print('special',x['clause'],x['status'])
matched=0; mismatch=[]
for z in a:
 if z['status']!='NAME_COUNT_MATCH':continue
 rows=by.get(z['subject'],[]);parents=[x for x in rows if x['relation']=='thuộc cấp tỉnh']; origins=[x for x in rows if x['relation']=='hình thành từ']; expected=set(z['origin_ids']); current={x['fact_id'] for x in origins}
 if len(parents)!=1 or current!=expected:mismatch.append((z['clause'],len(parents),len(current),len(expected),list(current-expected),list(expected-current)))
 else:matched+=1
print('unchanged matches',matched,'mismatches',mismatch)
