import pathlib,json,hashlib,collections
P=pathlib.Path(__file__).resolve().parent; B=P.parent/'historical_verification_20261212'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
a=read(P/'sample_reviews_updated.jsonl'); b=read(B/'sample_reviews_updated.jsonl')
assert len(a)==77 and [(x['source_id'],x['fact_id']) for x in a]==[(x['source_id'],x['fact_id']) for x in b]
assert collections.Counter(x['verdict'] for x in a)=={'PASS':3,'UNVERIFIED':74}
pending=[x for x in a if x['conditions']['C5'].get('review_status')=='PENDING_TEACHER_DECISION'];assert len(pending)==5 and all(x['conditions']['C5']['status']=='UNKNOWN' for x in pending)
u=collections.Counter(k for x in a for k,v in x['conditions'].items() if v['status']=='UNKNOWN');assert dict(u)=={'C1':10,'C2':70,'C3':4,'C4':42,'C5':47}
s=json.loads((P/'summary.json').read_text(encoding='utf8'));assert s['condition_unknown']==dict(u);assert all(x['qid_both'] is None for x in s['rows'])
assert hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((B/'popularity_results.jsonl').read_bytes()).digest()
assert hashlib.sha256((P/'candidate_facts_20_fields.jsonl').read_bytes()).digest()==hashlib.sha256((B/'candidate_facts_20_fields.jsonl').read_bytes()).digest()
assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
print('PASS: fixed 77 samples, five pending, C1-C5 totals, QID=NA, preserved products, PDF comparison')
