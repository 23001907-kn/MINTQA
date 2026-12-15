import pathlib,shutil,json,os
P=pathlib.Path(__file__).resolve().parent;B=P.parent/'week5_final_sync_20261212'
for n in ['summary.py','base_summary.py','benchmark_gaps.json','popularity_results.jsonl']:
 shutil.copy2(B/n,P/n)
s=(B/'render_report.py').read_text(encoding='utf8').replace("P=pathlib.Path('data/week5/runs/week5_final_sync_20261212')","P=pathlib.Path(__file__).resolve().parent")
(P/'render_report.py').write_text(s,encoding='utf8')
reviews=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
changes={x['fact_id']:x for x in (json.loads(y) for y in (P/'condition_change_log.jsonl').read_text(encoding='utf8').splitlines())}
with (B/'candidate_facts.jsonl').open(encoding='utf8') as src, (P/'candidate_facts.jsonl.tmp').open('w',encoding='utf8',newline='\n') as dst:
 for line in src:
  f=json.loads(line);ch=changes.get(f['fact_id'])
  if ch:
   c=f['checks_by_source'][ch['source_id']]; c['conditions']['C5']='PASS'; c['condition_evidence']['C5']=ch['evidence']; c['verification_evidence_file']=str(P/'sample_reviews_updated.jsonl')
  dst.write(json.dumps(f,ensure_ascii=False)+'\n')
 dst.flush();os.fsync(dst.fileno())
os.replace(P/'candidate_facts.jsonl.tmp',P/'candidate_facts.jsonl')
shutil.copy2(B/'candidate_facts_20_fields.jsonl',P/'candidate_facts_20_fields.jsonl')
print('updated extended candidate; 20 fields and popularity unchanged')
