import pathlib,json,hashlib,collections
P=pathlib.Path(__file__).resolve().parent;B=P.parent/'week5_final_sync_20261212'
def rows(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
old=rows(B/'sample_reviews_updated.jsonl');new=rows(P/'sample_reviews_updated.jsonl')
assert len(new)==len(old)==77
assert [(r['source_id'],r['fact_id']) for r in old]==[(r['source_id'],r['fact_id']) for r in new]
changes=rows(P/'condition_change_log.jsonl'); assert len(changes)==5
for ch in changes:
 e=ch['evidence'];assert e['remaining_answer'].casefold() not in e['proposed_question'].casefold()
 assert all(x.casefold() in e['evidence']['quote'].casefold() for x in e['candidate_answers'])
for r in new:
 expected='FAIL' if any(x['status']=='FAIL' for x in r['conditions'].values()) else 'UNVERIFIED' if any(x['status']=='UNKNOWN' for x in r['conditions'].values()) else 'PASS'
 assert r['verdict']==expected,(r['fact_id'],expected,r['verdict'])
rev=json.loads((P/'revision_S2-03-part-1.json').read_text(encoding='utf8'))['query']['pages'][0]['revisions'][0]
item=json.loads(rev['slots']['main']['content']);assert item['id']=='Q26575' and rev['revid']==2286091713 and 'P1365' not in item['claims']
assert hashlib.sha256((B/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).digest()
assert hashlib.sha256((B/'candidate_facts_20_fields.jsonl').read_bytes()).digest()==hashlib.sha256((P/'candidate_facts_20_fields.jsonl').read_bytes()).digest()
z=json.loads((P/'summary.json').read_text(encoding='utf8'));assert z['condition_unknown']['C5']==42 and z['sample_verdicts']=={'UNVERIFIED':74,'PASS':3}
assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
print('PASS: sample 77, five C5 citations, verdict rule, revision, identical popularity/20 fields, PDF 102 lines')
