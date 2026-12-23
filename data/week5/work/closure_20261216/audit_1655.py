import pathlib,json,re,collections,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts.week5_source1_parser_experimental import parse,norm
W=pathlib.Path('data/week5');O=W/'work/closure_20261216'; read=lambda p:[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]
gaz=[x for x in read(W/'work/source1_batch_stage_20261213_v2/gazette_clause_comparison_v3.jsonl') if x['resolution']=='1655' and 1<=x['clause']<=63 and x['status']!='EXTRA_OFFICIAL_CLAUSE'];facts=read(W/'delivery_current/candidate_facts_20_fields.jsonl')
def canonical(s):return norm(re.sub(r'\s*\(trước sắp xếp; cần định danh\)$','',s,flags=re.I)).casefold().rstrip('.')
out=[]
for g in gaz:
 cl=g['clause'];parents=[r for r in facts if r['fact_id']==f'S1-1655-{cl:03}-parent'];expected=parse(g['official_clause_text'])
 if expected is None and cl in (13,38):
  names={13:['xã Đất Mũi','xã Viên An','xã Tân Ân'],38:['xã Ninh Thạnh Lợi A','xã Ninh Thạnh Lợi']}[cl];expected=[{'object':x} for x in names]
 if len(parents)!=1 or expected is None:
  out.append({'clause':cl,'status':'UNRESOLVED_WITH_REASON','reason':'Thiếu parent duy nhất hoặc parser không tái dựng khoản.','quote':g['official_clause_text']});continue
 p=parents[0]; matches=[r for r in facts if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject']==p['subject']]
 exp=collections.Counter(canonical(e['object']) for e in expected);act=collections.Counter(canonical(r['object']) for r in matches)
 out.append({'clause':cl,'subject':p['subject'],'expected':dict(exp),'existing':dict(act),'expected_minus_existing':dict(exp-act),'existing_minus_expected':dict(act-exp),'duplicate_exact_names':{k:v for k,v in act.items() if v>1},'candidate_ids':[r['fact_id'] for r in matches],'status':'TEXT_TRIPLE_MATCH_IDENTITY_UNRESOLVED' if exp==act else 'UNRESOLVED_WITH_REASON','reason':'So sánh độc lập văn bản; địa bàn cũ, đồng nhất pháp lý, alias và trùng xuyên khoản chưa được kết luận.','quote':g['official_clause_text'],'gazette':g['official_gazette_file'],'gazette_sha256':g['official_gazette_pdf_sha256']})
assert len(out)==63
(O/'nq1655_clause_comparison.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf8');print('clauses',len(out),collections.Counter(x['status'] for x in out));print('differences',[(r['clause'],r.get('expected_minus_existing'),r.get('existing_minus_expected')) for r in out if r['status']=='UNRESOLVED_WITH_REASON'])
