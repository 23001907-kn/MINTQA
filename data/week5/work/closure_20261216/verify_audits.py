import json,pathlib,collections,hashlib
W=pathlib.Path('data/week5');O=W/'work/closure_20261216';read=lambda p:[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]
s=read(O/'source4_t2_ministries_reconciled.jsonl');c=collections.Counter(x['classification'] for x in s);assert len(s)==14 and c=={'UNCHANGED':5,'UPDATED_CANDIDATE':1,'NOT_SAME_T1_MINISTRY':2,'UNRESOLVED_WITH_REASON':6};assert len(read(O/'source4_t1_only_ministries.jsonl'))==6
q=read(O/'nq1655_clause_comparison.jsonl');assert len(q)==63 and len({x['clause'] for x in q})==63 and sum(x['status']=='TEXT_TRIPLE_MATCH_IDENTITY_UNRESOLVED' for x in q)==61
p=read(O/'source1_34_resolution_progress.jsonl');assert len(p)==34 and sum(r['signals_not_reviewed_extraction'] for r in p)==900 and all(r['extraction_status']=='PARTIAL' for r in p)
print('source4, NQ1655, 34-resolution invariants passed')
