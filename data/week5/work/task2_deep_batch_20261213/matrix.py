import json,pathlib,collections,hashlib
W=pathlib.Path('data/week5');P=W/'work/task2_deep_batch_20261213';B=W/'work/task2_batch_resolution_20261213'
r=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]; g={ (x['source_id'],x['fact_id']):x for x in (json.loads(y) for y in (B/'c2_grouped.jsonl').read_text(encoding='utf8').splitlines())}
mapping=json.loads((B/'relation_mapping.json').read_text(encoding='utf8'))
for m in mapping:
 m['direction']='subject mới → object cũ' if m['relation']=='hình thành từ' else ('subject → đơn vị chứa' if m['relation']=='thuộc cấp tỉnh' else 'sự kiện → thời điểm')
 m['inverse_candidate']='P1366 (object cũ → subject mới)' if m['relation']=='hình thành từ' else None
 m['inverse_evidence']='https://www.wikidata.org/wiki/Property:P1366' if m['inverse_candidate'] else None
 m['limitations']='Cần kiểm tra danh tính pháp lý, chiều quan hệ, phạm vi và thời gian; thiếu statement trên một item không chứng minh vắng toàn đồ thị.'
(P/'relation_mapping.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
m=[]
for x in r:
 if x['verdict']!='UNVERIFIED':continue
 cs=x['conditions'];u=[k for k,v in cs.items() if v['status']=='UNKNOWN'];prev=g.get((x['source_id'],x['fact_id']),{})
 m.append({'source_id':x['source_id'],'fact_id':x['fact_id'],'conditions':{k:v['status'] for k,v in cs.items()},'unknown_conditions':u,'evidence':{k:v.get('evidence') for k,v in cs.items() if v.get('evidence')},'missing_evidence':x['missing_evidence'],'property_candidate':prev.get('candidate_property'),'revisions':prev.get('revisions',[]),'next_action':'Kiểm tra danh tính Wikidata và statement tương đương tại T1; xử lý các UNKNOWN còn lại theo evidence riêng.'})
assert len(m)==70
m.sort(key=lambda x:(len(x['unknown_conditions']),x['source_id'],x['fact_id']))
(P/'verification_matrix.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in m),encoding='utf8')
c5=[]
for x in r:
 v=x['conditions']['C5']
 if v['status']!='UNKNOWN':continue
 ev=v.get('evidence') or {}; why=('PENDING_TEACHER_DECISION' if v.get('review_status')=='PENDING_TEACHER_DECISION' else ('Quan hệ hình thành từ có nhiều tiền thân; chưa chứng minh câu hỏi trực tiếp một đáp án mà không lộ đáp án.' if x['source_id'] in ('1','3') else 'Tỉnh mới và tiền thân cùng tên; câu loại trừ có nguy cơ lộ đáp án hoặc cần quy ước.'))
 c5.append({'source_id':x['source_id'],'fact_id':x['fact_id'],'subject':x['subject'],'relation':x['relation'],'object':x['object'],'evidence':ev,'result':'UNKNOWN','reason':why})
assert len(c5)==42
(P/'c5_unresolved.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in c5),encoding='utf8')
print('matrix',len(m),'c5 pending',sum(x['reason']=='PENDING_TEACHER_DECISION' for x in c5),'mapping',len(mapping))
