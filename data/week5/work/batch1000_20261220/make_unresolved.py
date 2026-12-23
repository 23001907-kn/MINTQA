import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/batch1000_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];f=read(p/'delivery_current/candidate_facts_20_fields.jsonl');old={x['fact_id'] for x in read(p/'work/global_bulk_20261220/combined_fact_mapping.jsonl')}; done={x['fact_id'] for x in read(w/'parent_mapping.jsonl')};loc={i for a in read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') for i in a.get('parent_ids',[])}; sub={x['fact_id'] for x in read(p/'work/sprint07_20261218/subject_fact_mapping.jsonl')}; unresolved=[]
for x in f:
 if x['source_id']!='1' or x['relation']!='thuộc cấp tỉnh' or x['fact_id'] in old|done:continue
 unresolved.append({'fact_id':x['fact_id'],'reason':'MISSING_CLAUSE_OR_SUBJECT_MAPPING' if x['fact_id'] not in loc or x['fact_id'] not in sub else 'SUBJECT_NAME_NOT_FOUND_IN_CLAUSE','status':'UNRESOLVED'})
assert len(unresolved)==175
(w/'parent_unresolved.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in unresolved),encoding='utf8');print(collections.Counter(x['reason'] for x in unresolved))
