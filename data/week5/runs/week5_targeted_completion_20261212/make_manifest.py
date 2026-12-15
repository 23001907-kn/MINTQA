import pathlib,hashlib,json,datetime
P=pathlib.Path(__file__).resolve().parent
names=['bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','candidate_facts.jsonl','summary.py','base_summary.py','source1_new_updated.jsonl','popularity_results.jsonl','sample_reviews_updated.jsonl','resolution_coverage.json','sample_triage.jsonl','history_metadata.json','viwiki_history_SHA256SUMS','pdf_comparison.json','test_targeted.py']
out={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'input':'week5_requirements_closure_20261212','new_candidates':2,'new_verified_verdicts':0,'gate':'PARTIAL','files':{}}
for n in names:
 p=P/n;out['files'][n]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(P/'manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({n:out['files'][n]['sha256'] for n in names[:5]+['popularity_results.jsonl']},indent=2))
