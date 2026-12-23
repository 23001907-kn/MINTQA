import pathlib,json
for r in map(json.loads,pathlib.Path('data/week5/work/final_execution_20261217/nq1655_185_scope_identity_review.jsonl').read_text(encoding='utf8').splitlines()):
 if r['same_name_pair_province_qualified']:print(r['fact_id'],r['subject_new'],r['object_old_as_text'],r['same_name_pair_province_qualified'])
