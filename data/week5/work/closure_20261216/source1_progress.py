import json,pathlib,collections
W=pathlib.Path('data/week5'); O=W/'work/closure_20261216'; load=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
flags=load(W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl');parents=load(W/'work/source1_batch_stage_20261213_v2/parent_34_resolution_reconciliation_20261213_v2.jsonl'); coverage=json.loads((W/'runs/week5_completion_20261213/source1_resolution_coverage.json').read_text(encoding='utf8'))
reviewed=set()
for p in (W/'work/continuation_20261216').glob('nq*_clauses.jsonl'):
 for r in load(p):reviewed.add((r['resolution'][:4],r['clause'],r['object']))
for r in load(W/'work/recovery_20261216/batch_four_resolutions.jsonl'):reviewed.add((r['resolution'],r['clause'],r['flag_object']))
facts={r['fact_id']:r for r in load(W/'work/task13_execution_20261214/new_candidates.jsonl')}
for r in load(W/'work/task13_execution_20261214/evidence.jsonl'):
 f=facts[r['fact_id']];obj=f['object'].removesuffix(' (trước sắp xếp; cần định danh)');reviewed.add(('1656',r['clause'],obj))
for r in flags:
 if r['resolution']=='1665' and r['clause']==27:reviewed.add((r['resolution'],r['clause'],r['object']))
assert len(flags)==1322
out=[]
for c in coverage:
 res=c['resolution'];fs=[r for r in flags if r['resolution']==res];ps=[r for r in parents if r['resolution']==res];processed=sum((r['resolution'],r['clause'],r['object']) in reviewed for r in fs)
 out.append({'resolution':res,'province':c['province'],'new_unit_clause_count_locator':len(ps),'new_unit_clause_count_is_complete':False,'signals_total':len(fs),'signals_reviewed_extraction_only':processed,'signals_not_reviewed_extraction':len(fs)-processed,'signals_final_adjudicated':0,'signals_final_adjudicated_note':'không coi kết quả trích xuất là phân xử danh tính và dedup hoàn chỉnh','extraction_status':'PARTIAL','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','priority_key':[len(fs)-processed,res],'parent_locator_evidence':'data/week5/work/source1_batch_stage_20261213_v2/parent_34_resolution_reconciliation_20261213_v2.jsonl','limitation':'Số khoản chỉ là locator đơn vị mới; chưa bao gồm toàn bộ điều về đơn vị không sắp xếp và Updated.'})
assert len(out)==34 and sum(r['signals_reviewed_extraction_only'] for r in out)==422 and sum(r['signals_not_reviewed_extraction'] for r in out)==900
out.sort(key=lambda r:r['priority_key']);(O/'source1_34_resolution_progress.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('resolved extraction',sum(r['signals_reviewed_extraction_only'] for r in out),'remaining',sum(r['signals_not_reviewed_extraction'] for r in out));print([(r['resolution'],r['new_unit_clause_count_locator'],r['signals_not_reviewed_extraction']) for r in out[:12]])

