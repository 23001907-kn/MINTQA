import collections,json,pathlib,re
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
def test_parent_reconciliation_covers_all_resolutions_and_preserves_exceptions():
 rows=read('parent_34_resolution_reconciliation_20261213_v2.jsonl');c=collections.Counter(x['status'] for x in rows)
 assert len(rows)==3194 and len({x['resolution'] for x in rows})==34
 assert c['NAME_AND_CLAUSE_MATCH_IDENTITY_PENDING']==3166
 assert c['SUBJECT_MISMATCH_REVIEW']==9 and c['SOURCE_CONFLICT_REVIEW']==2
 assert c['SPECIAL_DISTRICT_SCOPE_REVIEW']==13 and c['NOT_PARSED_CREATION_REVIEW']==4
 assert all(x['gazette_sha256'] and x['source_text'] for x in rows)
def test_spelling_corrections_preserve_clause_scope_and_source():
 rows=read('subject_spelling_corrections_20261213.jsonl');current={x['fact_id']:x for x in read('working_candidate_facts.jsonl')}
 assert len(rows)==37==len({x['fact_id'] for x in rows})
 assert len({(x['resolution'],x['clause']) for x in rows})==9
 for x in rows:
  r=current[x['fact_id']];assert r['subject']==x['after'] and x['before']!=x['after']
  assert r['subject_spelling_correction']==x and r['quote']==x['source_text'] and x['before_doc_url']
  assert re.match(r'^(?:S1-)?'+x['resolution']+r'-(?:1-)?'+str(x['clause']).zfill(3)+r'(?:-|$)',x['fact_id'])
  assert r.get('subject_qid') is None and r.get('check_result')!='PASS'
def test_quarantine_stays_out_of_delivery():
 p=pathlib.Path('data/week5/work/task1_delivery_stage_20261213/candidate_facts_20_fields.jsonl')
 rows=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
 assert len(rows)==12038 and 'S1-1679-003-parent' not in {x['fact_id'] for x in rows}
 assert all(len(x)==20 for x in rows)