import json,pathlib,collections,hashlib
W=pathlib.Path('data/week5');P=W/'work/task13_completion_20261213';S=P/'delivery_stage'
facts=[json.loads(x) for x in (S/'candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
labels=['New','Updated','KG-new'];out=[]
for s in map(str,range(1,8)):
 a=[x for x in facts if s in str(x['source_id']).split('|')]
 counts=collections.Counter(x['label'] for x in a)
 out.append({'source_id':s,'candidate_ids':len(a),'candidate_by_label':{k:counts[k] for k in labels},'raw':None,'unique_semantic':None,'verified_both_qid':None,'exact_effective_date':None,'distinct_events':None,'status':'PARTIAL','universe_closed':False,'reason':'Kiểm kê hoặc định danh/ngày chưa được hoàn tất; số ID không chứng minh số fact duy nhất.'})
(P/'source_universes.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
before=[json.loads(x) for x in (W/'delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
before_ids={r['fact_id'] for r in before}
new=[x for x in facts if x['fact_id'] not in before_ids]
new27=[json.loads(x) for x in (W/'work/task1_semantic_scan_20261213/new_candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
print('new',[(x['fact_id'],x['label']) for x in new],'27_before',sum(x['fact_id'] in {y['fact_id'] for y in before} for x in new27))
print('sources',[(x['source_id'],x['candidate_ids'],x['candidate_by_label']) for x in out])
loc=[json.loads(x) for x in (W/'work/task1_bulk_source1_20261213/gazette_locator.jsonl').read_text(encoding='utf8').splitlines()]
print('locator',len(loc),'unique_prefix',sum(len(x['gazette_pages_prefix'])==1 for x in loc),'unique_full',sum(len(x['gazette_pages_full_quote'])==1 for x in loc),'typed_literal',sum(x['object_typed_literal_in_clause'] for x in loc),'unresolved',sum(x['status']=='UNRESOLVED' for x in loc))
