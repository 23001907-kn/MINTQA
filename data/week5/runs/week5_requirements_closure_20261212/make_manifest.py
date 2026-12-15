import pathlib,json,hashlib,datetime
P=pathlib.Path(__file__).resolve().parent
p=P/'historical_sources.json';o=json.loads(p.read_text(encoding='utf8'));o['discovered_later_fallback']={'url':'https://openbsd.c3sl.ufpr.br/wikipedia/viwiki/20260701/','listed_compressed_size':'1.1 GB','note':'2026-07-01 later than requested T1; listing alone does not establish earliest downloadable snapshot; not downloaded or scanned under current instruction not to rerun a 2026 dump.'};p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
files=['bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','candidate_facts.jsonl','summary.py','base_summary.py','popularity_results.jsonl','sample_reviews_updated.jsonl','historical_sources.json','pdf_comparison.json']
m={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_run':'historical_verification_20261212','verdicts':{'PASS':3,'FAIL':0,'UNVERIFIED':74},'c5_pending_teacher_decision':5,'artifacts':{}}
for n in files:
 p=P/n;m['artifacts'][n]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(P/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(m['artifacts'],ensure_ascii=False,indent=2))
