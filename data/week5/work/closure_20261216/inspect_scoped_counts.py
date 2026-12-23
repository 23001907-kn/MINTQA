import pathlib,json,re,collections
F=[json.loads(x) for x in pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').open(encoding='utf8')];groups=collections.defaultdict(collections.Counter)
for r in F:
 for src in str(r['source_id']).split('|'):
  c=groups[(src,r['label'])];c['ids']+=1
  if re.fullmatch(r'Q[1-9][0-9]*',str(r['subject_qid'])) and re.fullmatch(r'Q[1-9][0-9]*',str(r['object_qid'])):c['both_qid_fields']+=1
  if r['effective_date']:c['date_populated']+=1
  if r['check_result']=='PASS':c['candidate_pass_field']+=1
for k,v in groups.items():print(k,dict(v))
