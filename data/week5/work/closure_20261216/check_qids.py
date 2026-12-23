import pathlib,json,re
for x in map(json.loads,pathlib.Path('data/week5/delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()):
 if re.fullmatch('Q[1-9][0-9]*',str(x['subject_qid'])) and re.fullmatch('Q[1-9][0-9]*',str(x['object_qid'])):print(x['fact_id'],x['relation'],x['subject_qid'],x['object_qid'])
