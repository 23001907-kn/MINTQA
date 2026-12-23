import collections,json,pathlib,hashlib,re,unicodedata
W=pathlib.Path('data/week5'); O=W/'work/recovery_20261216'; D=W/'delivery_current'
def read(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
def test_legal_corrections_and_preserved_data():
 rows=read(D/'candidate_facts_20_fields.jsonl'); byid={r['fact_id']:r for r in rows}; assert len(byid)==len(rows) and all(len(r)==20 for r in rows)
 evidence=read(O/'batch_four_resolutions.jsonl'); assert len(evidence)==10
 for e in evidence:
  assert byid[e['fact_id']]==e['after'] and e['after']['check_result']=='UNVERIFIED'
  assert hashlib.sha256(pathlib.Path(e['gazette_file']).read_bytes()).hexdigest()==e['gazette_sha256']
  assert e['flag_object'] in e['quote'] or (e['resolution']=='1675' and e['flag_object'].removeprefix('phường ') in e['quote'])
 e=json.loads((O/'nq1665_clause27_correction.json').read_text(encoding='utf8'))
 assert byid[e['after']['fact_id']]==e['after'] and byid[e['added']['fact_id']]==e['added']
 assert collections.Counter(x['verdict'] for x in read(W/'work/task2_deep_batch_20261213/sample_reviews_updated.jsonl'))=={'PASS':7,'UNVERIFIED':70}
 assert len(read(D/'popularity_results.jsonl'))==1000

def test_scoped_1656_review():
 review=read(O/'nq1656_scoped_review.jsonl'); assert len(review)==146 and len({r['fact_id'] for r in review})==146
 for r in review:
  if r['status']=='VERIFIED_UNIQUE_IN_REVIEWED_SCOPE':
   assert not r['same_clause_collisions'] and not r['existing_exact_record_candidates'] and re.sub(r'^(xã|phường|thị trấn) ', '', r['object_identity']['name_as_in_clause']).replace('thuỵ','thụy') in unicodedata.normalize('NFC',r['quote']).casefold().replace('thuỵ','thụy')
  else: assert r['status']=='UNRESOLVED'

