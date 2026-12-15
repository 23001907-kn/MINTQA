import hashlib,json,pathlib,random,shutil
P=pathlib.Path('data/week5/final_three_tasks_20261211');old=pathlib.Path('data/week5/final_review_20261211');R=pathlib.Path('data/week5/runs')
for n in ['candidate_facts.jsonl','popularity_results.jsonl','sample_reviews.jsonl','benchmark_gaps.json','network_probes.json','bot_summary.json']:
 with (old/n).open('rb') as s,(P/n).open('xb') as d:shutil.copyfileobj(s,d)
def rows(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as g:
  for b in iter(lambda:g.read(1048576),b''):h.update(b)
 return h.hexdigest()
result=[]
for sid in range(1,8):
 u=R/('prompt07b_20261209/universe_1_v2.jsonl' if sid==1 else f'prompt07a_20261209/universe_{sid}.jsonl' if sid<=5 else f'prompt10a_20261209/universe_{sid}.jsonl')
 s=R/('prompt07b_20261209/sample_1_v2.jsonl' if sid==1 else f'prompt07a_20261209/sample_{sid}.jsonl' if sid<=5 else f'prompt10a_20261209/sample_{sid}.jsonl')
 ids=sorted(x['fact_id'] for x in rows(u)); sample=[x['fact_id'] for x in rows(s)];expected=random.Random(20261204).sample(ids,min(30,len(ids)))
 result.append({'source':sid,'N':len(ids),'n':len(sample),'universe_sha256':sha(u),'sample_sha256':sha(s),'algorithm_match':set(expected)==set(sample),'sample_duplicates':len(sample)-len(set(sample)),'candidate_ids':sample})
(P/'sample_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['source'],x['N'],x['n'],x['algorithm_match']) for x in result])