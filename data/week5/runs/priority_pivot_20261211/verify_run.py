import collections,json,pathlib,sys
P=pathlib.Path('data/week5/runs/priority_pivot_20261211')
def read(n):
 with (P/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
samples=read('label_validation_results.jsonl');cand=read('upd_candidates.jsonl');verified=read('upd_verified.jsonl');official=read('vi_upd_questions.jsonl');draft=read('vi_upd_drafts.jsonl');queue=read('manual_review_queue.jsonl')
assert len({(x['source_id'],x['fact_id']) for x in samples})==len(samples)
assert len({x['fact_id'] for x in cand})==len(cand)
assert all(x['validation_status']=='PASS' for x in verified)
assert all(x.get('status')=='VERIFIED' for x in official)
assert all(x.get('status')=='DRAFT_UNVERIFIED' for x in draft)
assert all(set(x['conditions'])=={'C1','C2','C3','C4','C5'} for x in samples)
assert len(queue)==len(samples)+len(cand)
assert all(x['verdict'] in ('PASS','FAIL','UNVERIFIED') for x in samples)
gap=json.loads((P/'vi_upd_gap_report.json').read_text(encoding='utf8'))
assert gap['candidate_distinct_by_id']==len(cand) and gap['draft_questions']==len(draft)
assert gap['verified_updated_facts']==len(verified) and gap['official_vi_upd_questions']==len(official)
print(json.dumps({'sample':len(samples),'verdicts':dict(collections.Counter(x['verdict'] for x in samples)),'candidates':len(cand),'verified':len(verified),'official_questions':len(official),'drafts':len(draft),'queue':len(queue),'exit_code':0},ensure_ascii=False))