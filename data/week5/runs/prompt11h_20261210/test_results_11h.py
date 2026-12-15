import json,pathlib,hashlib,collections
P=pathlib.Path('data/week5/runs/prompt11h_20261210')
def test_eof_outputs_and_locked_inputs():
 a=json.loads((P/'baseline_checkpoint.json').read_text(encoding='utf8'));b=json.loads((P/'checkpoint.json').read_text(encoding='utf8'));r=json.loads((P/'fact_pop_dump2026_alias_current.json').read_text(encoding='utf8'))
 assert b['eof'] and b['complete_valid'] and not b['parser_errors'] and b['hashes']==a['hashes']
 assert hashlib.sha256((P/'baseline_checkpoint.json').read_bytes()).hexdigest()=='b96b9e3a6c446ca01710d00b469c6ed3a98f39d6e88f6fcbb806479aaef13b00'
 assert len(r)==1000 and len({x['fact_id'] for x in r})==1000
 assert all(x['relation'] and x['sample_provenance'] for x in r)
 for policy in b['policies']:
  assert all(x<=y for x,y in zip(a['counts'][policy],b['counts'][policy]))
  assert all(b['evidence'][policy].get(k)==v for k,v in a['evidence'][policy].items())
  for row,count in zip(r,b['counts'][policy]):
   x=row['results'][policy]
   if x['status']=='NA': assert x['fact_pop_2026'] is None
   else:
    assert x['fact_pop_2026']==count and x['status']==('computed' if count else 'zero_verified')

def test_evidence_reviews_reference_actual_output():
 rows={r['fact_id']:r for r in json.loads((P/'fact_results.json').read_text(encoding='utf8'))}
 reviews=[json.loads(x) for x in (P/'evidence_review.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(reviews)==4
 for r in reviews:
  evidence=rows[r['fact_id']]['results']['legacy_compatible']['evidence'];assert evidence['pageid']==r['pageid'] and evidence['title']==r['title']