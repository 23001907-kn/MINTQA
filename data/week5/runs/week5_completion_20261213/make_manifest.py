import pathlib,hashlib,json,datetime
P=pathlib.Path(__file__).resolve().parent
names=['bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','candidate_facts.jsonl','summary.py','base_summary.py','source1_new_updated.jsonl','popularity_results.jsonl','sample_reviews_updated.jsonl','source1_resolution_coverage.json','sample_replay_audit.json','pdf_comparison.json','test_completion.py']
o={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_run':'week5_source_completeness_20261212','new_candidate_New':67,'new_verdicts':0,'sample_scope_warning':'Source 1 previous sample is not reproducible from current provisional universe; replay is diagnostic only.','gate':'PARTIAL','files':{}}
for n in names:
 p=P/n;o['files'][n]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(P/'manifest.json').write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({n:o['files'][n]['sha256'] for n in ['bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','summary.py','popularity_results.jsonl']},indent=2))
