import pathlib,json,shutil,os,hashlib
B=pathlib.Path('data/week5/runs/historical_verification_20261212'); P=pathlib.Path('data/week5/runs/week5_requirements_closure_20261212')
P.mkdir(exist_ok=False)
for n in ['summary.py','base_summary.py','render_report.py','benchmark_gaps.json','popularity_results.jsonl','candidate_facts_20_fields.jsonl']:
 shutil.copy2(B/n,P/n)
changes=[json.loads(x) for x in (B/'condition_change_log.jsonl').read_text(encoding='utf8').splitlines()]; ids={c['fact_id'] for c in changes};assert len(ids)==5
reviews=[json.loads(x) for x in (B/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
for r in reviews:
 if r['fact_id'] in ids:
  c=r['conditions']['C5'];assert c['status']=='PASS';c['status']='UNKNOWN';c['review_status']='PENDING_TEACHER_DECISION';c['decision_reason']='Cách hỏi loại trừ các tiền thân khác chưa được cô chấp nhận; dữ kiện đáp án tạm giữ để rà soát.'
  r.setdefault('missing_evidence',[]).append({'condition':'C5','status':'PENDING_TEACHER_DECISION','reason':c['decision_reason']})
  assert r['verdict']=='UNVERIFIED'
with (P/'sample_reviews_updated.jsonl').open('w',encoding='utf8',newline='\n') as f:
 for r in reviews:f.write(json.dumps(r,ensure_ascii=False)+'\n')
with (B/'candidate_facts.jsonl').open(encoding='utf8') as src,(P/'candidate_facts.jsonl').open('w',encoding='utf8',newline='\n') as dst:
 for l in src:
  x=json.loads(l)
  if x['fact_id'] in ids:
   v=x['checks_by_source']['1'];v['conditions']['C5']='UNKNOWN';v['condition_evidence']['C5']['review_status']='PENDING_TEACHER_DECISION';v['verification_evidence_file']=str(P/'sample_reviews_updated.jsonl')
  dst.write(json.dumps(x,ensure_ascii=False)+'\n')
s=(P/'base_summary.py').read_text(encoding='utf8')
s=s.replace("'qid_both':sum(validqid(x.get('subject_qid')) and validqid(x.get('object_qid')) for x in rr)","'qid_both':None")
s=s.replace("f\"{x['source_id']:<8} {x['label']:<10} {x['raw_available_universe_rows']:>5}   {x['unique_source_fact_ids']:>6}   {x['qid_both']:>5}","f\"{x['source_id']:<8} {x['label']:<10} {x['raw_available_universe_rows']:>5}   {x['unique_source_fact_ids']:>6}   {str(x['qid_both'] if x['qid_both'] is not None else 'NA'):>5}")
s=s.replace("'qid_scope':'QID syntax only, not proof of identity'","'qid_scope':'NA: QID identity validation incomplete; syntax count is not verified count'")
(P/'base_summary.py').write_text(s,encoding='utf8')
s=(P/'summary.py').read_text(encoding='utf8')
s=s.replace("z['qid_unique']=sum(bool(x.get('subject_qid') and x.get('object_qid')) for x in facts)","z['qid_unique']='NA'")
s=s.replace("'QID2 la dung cu phap; ngay co truong chua phai tat ca da xac minh.'","'QID=NA: chua xac minh danh tinh; ngay la truong co san, chua xac minh het.'")
s=s.replace("'C5: 5 cau loai tru tien than khac; can xac nhan cach hoi.'","'C5: 5 cau loai tru tien than khac CHO CO QUYET DINH.'")
(P/'summary.py').write_text(s,encoding='utf8')
scope={'20250101':'https://dumps.wikimedia.org/viwiki/20250101/','20241201':'https://dumps.wikimedia.org/viwiki/20241201/','archive_search_20250101':'https://archive.org/advancedsearch.php?q=identifier%3Aviwiki-20250101&output=json','archive_search_20241201':'https://archive.org/advancedsearch.php?q=identifier%3Aviwiki-20241201&output=json','result':'Web open returned inaccessible for all four URLs. This does not prove archive does not exist. No valid complete historical corpus with verified checksum locally established; fact_pop T1, F/R, median/zero and T1-vs-2026 remain NA.'}
(P/'historical_sources.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('run created',P,'pending C5',sorted(ids))
