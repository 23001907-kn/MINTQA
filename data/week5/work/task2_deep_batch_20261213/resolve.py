import json,pathlib,hashlib,collections,re
W=pathlib.Path('data/week5');P=W/'work/task2_deep_batch_20261213'; src=W/'work/task2_batch_resolution_20261213/sample_reviews_updated.jsonl'
rows=[json.loads(x) for x in src.read_text(encoding='utf8').splitlines()]
ids=['S1-1658-066-origin-1','S1-1662-045-origin-1','S1-1663-061-origin-1','S1-1671-106-origin-3','S1-1673-008-origin-1','S1-1673-028-origin-3','S1-1674-021-origin-4','S1-1676-139-origin-1','S1-1681-017-origin-2','S1-1681-019-origin-1','S1-1683-051-origin-1','S1-1687-029-origin-3']
ministries={'S3-04A-NNMT-01','S3-04A-NNMT-02','S3-04B-01-02','S3-04B-02-02','S3-04B-04-02','S3-04B-05-02'}
changes=[]
for r in rows:
 fid=r['fact_id']
 if fid in ids:
  c=r['conditions']['C1']['evidence']; num=re.search(r'(\d{4})/NQ',c['resolution']).group(1);clause=c['clause'];pdf=pathlib.Path(c['pdf_path']);assert r['conditions']['C4']['status']=='UNKNOWN'
  e={'subject_temp_id':f'TEMP-NEW-NQ{num}-A1-C{clause:03d}','object_temp_id':f'TEMP-OLD-{fid}','is_wikidata_qid':False,'subject':r['subject'],'object':r['object'],'basis':'Đối chiếu trực tiếp từng khoản PDF ký số: tên, loại đơn vị, thành phần và phạm vi toàn bộ. Mã phân biệt đơn vị trước và sau.','pdf_path':str(pdf).replace('\\','/'),'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'page':c['page'],'article':1,'clause':clause,'url':c['url'],'quote':c['quote'],'scope':'toàn bộ diện tích và dân số'}
  r['conditions']['C4']={'status':'PASS','evidence':e};changes.append({'source_id':'1','fact_id':fid,'condition':'C4','before':'UNKNOWN','after':'PASS','evidence':e})
 if fid in ministries:
  c=r['conditions']['C1']['evidence'];pdf=pathlib.Path(c['independent_official_pdf']);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==c['official_pdf_sha256'] and r['conditions']['C4']['status']=='UNKNOWN'
  e={'subject_temp_id':'TEMP-ORG-NEW-'+fid.rsplit('-',1)[0],'object_temp_id':'TEMP-ORG-OLD-'+fid,'is_wikidata_qid':False,'subject':r['subject'],'object':r['object'],'basis':'Chú thích 12 báo cáo Bộ Tư pháp xác định các bộ hợp nhất và tên bộ sau hợp nhất; đối tượng tiền thân có tên khác. Không kết luận danh tính pháp lý bộ tiền thân cùng tên.','pdf_path':str(pdf).replace('\\','/'),'pdf_sha256':c['official_pdf_sha256'],'pages':[62,63],'url':c['url'],'quote':c['quote']}
  r['conditions']['C4']={'status':'PASS','evidence':e};changes.append({'source_id':'3','fact_id':fid,'condition':'C4','before':'UNKNOWN','after':'PASS','evidence':e})
 if fid=='S1-1662-061-origin-1':
  assert r['conditions']['C5']['status']=='UNKNOWN'
  e={'question':'Theo khoản 61 Điều 1 Nghị quyết 1662/NQ-UBTVQH15, thị trấn nào được sắp xếp toàn bộ để hình thành xã Đồng Phú mới?','answer':'thị trấn Tân Phú (huyện Đồng Phú)','answer_set':['thị trấn Tân Phú (huyện Đồng Phú)'],'reason':'Khoản 61 liệt kê một thị trấn Tân Phú và hai xã Tân Tiến, Tân Lập; chỉ một tiền thân là thị trấn. Không nêu đáp án trong câu hỏi.','url':r['conditions']['C1']['evidence']['url'],'pdf_path':r['conditions']['C1']['evidence']['pdf_path'],'page':5,'article':1,'clause':61,'quote':r['conditions']['C1']['evidence']['quote']}
  r['conditions']['C5']={'status':'PASS','evidence':e};changes.append({'source_id':'1','fact_id':fid,'condition':'C5','before':'UNKNOWN','after':'PASS','evidence':e})
 # recalculate verdict, treating teacher pending as unknown
 statuses=[v['status'] for v in r['conditions'].values()]
 old=r['verdict']; r['verdict']='FAIL' if 'FAIL' in statuses else ('PASS' if all(s in ('PASS','N/A') for s in statuses) else 'UNVERIFIED')
 assert r['verdict']==old
 r['missing_evidence']=[{'condition':k,'status':v.get('review_status',v['status']),'evidence':v.get('evidence')} for k,v in r['conditions'].items() if v['status']=='UNKNOWN']
assert len(changes)==19 and sum(c['condition']=='C4' for c in changes)==18
(P/'sample_reviews_updated.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
(P/'condition_changes.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in changes),encoding='utf8')
print('verdict',dict(collections.Counter(x['verdict'] for x in rows)),'unknown',dict(collections.Counter(k for x in rows for k,v in x['conditions'].items() if v['status']=='UNKNOWN')))
