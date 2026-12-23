import json,pathlib,hashlib,collections
W=pathlib.Path('data/week5'); D=W/'delivery_current'; O=W/'work/continuation_20261216'
facts=[json.loads(s) for s in (D/'candidate_facts_20_fields.jsonl').open(encoding='utf8')]; lookup={r['fact_id']:r for r in facts}
evidence=[]
for p in O.glob('nq*_clauses.jsonl'):
 evidence.extend(json.loads(s) for s in p.open(encoding='utf8'))
assert len(evidence)==265, len(evidence)
assert len({e['fact_id'] for e in evidence})==len(evidence)
for e in evidence:
 r=lookup[e['fact_id']];assert r['source_id']=='1' and r['relation']=='hình thành từ' and r['check_result']=='UNVERIFIED' and e['quote']==r['quote'] and e['gazette_pages'];assert e['scope'] in ('whole','partial','remainder');assert hashlib.sha256(pathlib.Path(e['gazette_file']).read_bytes()).hexdigest()==e['gazette_sha256']
assert len(facts)==12487 and len(lookup)==len(facts) and all(len(r)==20 for r in facts)
print('validated',len(evidence),'new candidate evidence entries',dict(collections.Counter(e['resolution'] for e in evidence)))

