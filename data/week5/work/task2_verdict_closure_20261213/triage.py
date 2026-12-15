import json,collections,pathlib,hashlib
src=pathlib.Path('data/week5/work/task2_c4_20261213/sample_reviews_updated.jsonl')
out=pathlib.Path('data/week5/work/task2_verdict_closure_20261213')
out.mkdir(parents=True,exist_ok=True)
rows=[json.loads(s) for s in src.read_text(encoding='utf-8').splitlines() if s]
triage=[]
for r in rows:
 if r['verdict']!='UNVERIFIED': continue
 cs=r['conditions']
 unknown=[k for k,v in cs.items() if v.get('status') in ('UNKNOWN','UNVERIFIED','PENDING_TEACHER_DECISION')]
 evidence={k:v.get('evidence') for k,v in cs.items() if v.get('evidence')}
 missing=[{'condition':k,'evidence_needed':str(cs[k].get('evidence') or '')} for k in unknown]
 triage.append({'fact_id':r['fact_id'],'source_id':r['source_id'],'label':r['label'],'conditions':{k:v.get('status') for k,v in cs.items()},'unknown':unknown,'unknown_count':len(unknown),'available_evidence':evidence,'missing_evidence':missing,'verdict':r['verdict'],'classification':'needs_independent_verification'})
triage.sort(key=lambda x:(x['unknown_count'],x['source_id'],x['fact_id']))
(out/'triage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in triage),encoding='utf-8')
print('rows',len(rows),'unverified',len(triage),'sha256',hashlib.sha256(src.read_bytes()).hexdigest())
print('unknown_counts',dict(collections.Counter(len(x['unknown']) for x in triage)))
