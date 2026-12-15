import json,collections,pathlib,hashlib
W=pathlib.Path('data/week5');P=W/'work/task2_batch_resolution_20261213';R=[json.loads(x) for x in (W/'work/task2_batch_resolution_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
defs={('1','hình thành từ'):('P1365','PARTIAL_EQUIVALENCE','Replaces thể hiện kế thừa; không tự chứng minh sắp xếp một phần hoặc phần còn lại.','https://www.wikidata.org/wiki/Property:P1365'),('2','hình thành từ'):('P1365','PARTIAL_EQUIVALENCE','Thay thế thực thể không nhất thiết tương đương hình thành từ hợp nhất; cần chứng minh danh tính và QID tái sử dụng.','https://www.wikidata.org/wiki/Property:P1365'),('3','hình thành từ'):('P1365','PARTIAL_EQUIVALENCE','Replaces mô tả kế thừa tổ chức; không mặc định tương đương hợp nhất hoặc liên tục pháp lý.','https://www.wikidata.org/wiki/Property:P1365'),('1','thuộc cấp tỉnh'):('P131','PARTIAL_EQUIVALENCE','P131 biểu thị đơn vị hành chính chứa đối tượng; cần kiểm tra cấp trực tiếp và thời gian P580/P582.','https://www.wikidata.org/wiki/Property:P131'),('7','ngày diễn ra cuộc đua'):('P585','UNRESOLVED','P585 có thể gắn sự kiện hoặc cuộc đua; P582 ghi thời điểm kết thúc, không tự tương đương ngày đua.','https://www.wikidata.org/wiki/Property:P585')}
m=[]
for (s,r),(prop,status,reason,url) in defs.items():
 m.append({'source_id':s,'relation':r,'candidate_property':prop,'semantic_equivalence':reason,'qualifiers':['P580','P582','P585'],'mapping_status':status,'evidence':url,'count':sum(x['source_id']==s and x['relation']==r and x['conditions']['C2']['status']=='UNKNOWN' for x in R)})
(P/'relation_mapping.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
groups=[]
for folder in [W/'work/task2_verdict_closure_20261213',W/'work/task2_closure_round2_20261213']:
 for line in (folder/'revision_groups.jsonl').read_text(encoding='utf8').splitlines():
  g=json.loads(line);rid=g.get('revision_id')
  if not rid:continue
  q=g['qid_candidate']; f=folder/'wikidata_api'/f'revision_{q}.json';data=json.loads(f.read_text(encoding='utf8'));page=data['query']['pages'][0];rev=page['revisions'][0];body=json.loads(rev['slots']['main']['content'])
  assert rev['revid']==rid and rev['timestamp']<= '2024-12-31T16:59:59Z' and body['id']==q
  claims={}
  for prop in ('P31','P17','P131','P1365','P580','P582','P585'):
   claims[prop]=body.get('claims',{}).get(prop,[])
  groups.append({'subject_candidate':g['subject'],'fact_ids':g['fact_ids'],'qid_candidate':q,'qid_identity_verified':False,'revision_id':rid,'timestamp':rev['timestamp'],'revision_url':f'https://www.wikidata.org/w/index.php?oldid={rid}','response_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'claims':claims,'conclusion':'Chưa đủ đối chiếu pháp lý để xác định QID cùng hay khác danh tính; giữ C2 UNKNOWN.'})
(P/'revision_audit.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in groups),encoding='utf8')
out=[]
for x in R:
 if x['conditions']['C2']['status']!='UNKNOWN':continue
 matches=[g for g in groups if x['fact_id'] in g['fact_ids']]
 out.append({'source_id':x['source_id'],'fact_id':x['fact_id'],'subject':x['subject'],'relation':x['relation'],'object':x['object'],'C1':x['conditions']['C1']['status'],'C4':x['conditions']['C4']['status'],'C5':x['conditions']['C5']['status'],'candidate_property':defs.get((x['source_id'],x['relation']),('UNRESOLVED',))[0],'revisions':[{'qid_candidate':g['qid_candidate'],'id':g['revision_id'],'timestamp':g['timestamp']} for g in matches],'qid_identity_verified':False,'legal_evidence':x['conditions']['C1'].get('evidence'),'C2':'UNKNOWN'})
assert len(out)==70 and len(groups)==18
(P/'c2_grouped.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
c5=[{'source_id':x['source_id'],'fact_id':x['fact_id'],'relation':x['relation'],'subject':x['subject'],'object':x['object'],'conditions':x['conditions']['C5'],'current_verdict':x['verdict']} for x in R if x['conditions']['C5']['status']=='UNKNOWN']
assert len(c5)==43
(P/'c5_grouped.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in c5),encoding='utf8')
print('C2',len(out),'relation groups',len(m),'revisions audited',len(groups),'C5',len(c5),'C5 pending',sum(x['conditions'].get('review_status')=='PENDING_TEACHER_DECISION' for x in c5))
