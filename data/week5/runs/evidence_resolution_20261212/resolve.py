import pathlib,json,hashlib,os,collections,datetime,sys
P=pathlib.Path('data/week5/runs/evidence_resolution_20261212'); BASE=pathlib.Path('data/week5/runs/week5_completion_20261212')
def load(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def savej(n,a):
 temp=P/(n+'.tmp')
 with temp.open('w',encoding='utf8',newline='\n') as f:
  for x in a:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  f.flush();os.fsync(f.fileno())
 os.replace(temp,P/n)
source=BASE/'sample_verification_final.jsonl';sourcehash=sha(source);prior=load(source);assert len(prior)==77 and len({(x['fact_id'],x['source_id']) for x in prior})==77
cachepath=pathlib.Path('data/week5/recovery_20261211/wikidata_t1_responses.json');cache=json.loads(cachepath.read_text(encoding='utf8'))
w=next(x for x in cache if x['qid']=='Q128426003');rev=w['response']['query']['pages'][0]['revisions'][0];item=json.loads(rev['slots']['main']['content']);claims=item['claims']
assert rev['revid']==2281058729 and rev['timestamp']<='2024-12-31T16:59:59Z' and 'P276' not in claims
qns=['https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/12/1608-ttg.signed.pdf','https://quangninh.gov.vn/chuyen-de/hotroDNNVV/Trang/ChiTietTinTuc.aspx?nid=149006','https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/2129-ttg.signed.pdf','https://baochinhphu.vn/phe-chuan-ket-qua-bau-mien-nhiem-chuc-vu-chu-tich-ubnd-tinh-quang-ninh-102250924104630482.htm','https://quangninh.gov.vn/chuyen-de/mttqvoicutri/Trang/ChiTietTinTuc.aspx?nid=161659']
registry=[
 {'id':'VN-NEW-990001','name':'phường Long Tuyền mới 2025, Cần Thơ','basis':'1668/NQ-UBTVQH15 Điều 1 khoản 7','local_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1668.pdf','page':2,'is_wikidata_qid':False},
 {'id':'VN-NEW-990002','name':'phường Long Tuyền cũ, Cần Thơ','basis':'1668/NQ-UBTVQH15 Điều 1 khoản 7, phần còn lại sau khoản 4','local_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1668.pdf','page':2,'is_wikidata_qid':False},
 {'id':'VN-NEW-990003','name':'phường Lê Ích Mộc mới 2025, Hải Phòng','basis':'1669/NQ-UBTVQH15 Điều 1 khoản 7','local_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1669.pdf','page':2,'is_wikidata_qid':False},
 {'id':'VN-NEW-990004','name':'phường Lê Hồng Phong cũ, Hải Phòng','basis':'1669/NQ-UBTVQH15 Điều 1 khoản 7, phần còn lại sau khoản 2','local_pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/1669.pdf','page':2,'is_wikidata_qid':False},
 {'id':'VN-NEW-990005','name':'tỉnh Quảng Ninh cùng thực thể trước và sau 2025','basis':'202/2025/QH15 Điều 1 khoản 24: không thực hiện sắp xếp','local_pdf':str(BASE/'qd_202_2025.pdf'),'page':4,'is_wikidata_qid':False},
 {'id':'VN-NEW-990006','name':'Phạm Đức Ấn, Chủ tịch UBND tỉnh Quảng Ninh theo QĐ 1608/QĐ-TTg','basis':qns[0],'is_wikidata_qid':False},
 {'id':'VN-NEW-990007','name':'Bùi Văn Khắng, Chủ tịch UBND tỉnh Quảng Ninh theo QĐ 2129/QĐ-TTg','basis':qns[2],'is_wikidata_qid':False}]
updates={
 '1668-1-007-manual02a4-02':{'C4':{'status':'PASS','evidence':{'subject_temp_id':'VN-NEW-990001','object_temp_id':'VN-NEW-990002','article':'Điều 1 khoản 7, có tham chiếu khoản 4','pdf':registry[0]['local_pdf'],'page':2,'reason':'Phường mới từ Long Hòa và phần còn lại Long Tuyền cũ; hai thực thể cùng tên ranh giới khác nhau.'}}},
 '1669-1-007-manual02a4-02':{'C4':{'status':'PASS','evidence':{'subject_temp_id':'VN-NEW-990003','object_temp_id':'VN-NEW-990004','article':'Điều 1 khoản 7, có tham chiếu khoản 2','pdf':registry[2]['local_pdf'],'page':2,'reason':'Lê Ích Mộc mới được hình thành từ Quảng Thanh, phần còn lại Lê Hồng Phong và Quang Trung theo khoản 7.'}}},
 'S2-03A-UPD-QUANGNINH-CHUTICH':{
  'C3':{'status':'PASS','evidence':{'old':'Phạm Đức Ấn','new':'Bùi Văn Khắng','subject':'Quảng Ninh không sắp xếp theo NQ 202 Điều 1 khoản 24','official_change_date':'2025-09-23','intermediate_values':[],'intermediate_note':'Quyết định 2122 miễn nhiệm người cũ, 2129 phê chuẩn người mới cùng ngày; chưa tìm thấy người giữ chức chính thức trung gian. Chức quyền/phụ trách không coi là đáp án.','urls':qns,'limitations':'Nguồn quan sát ngày 31/12, không chứng minh bằng log từng phút đến 23:59:59.'}},
  'C4':{'status':'PASS','evidence':{'subject_temp_id':'VN-NEW-990005','old_temp_id':'VN-NEW-990006','object_temp_id':'VN-NEW-990007','urls':qns,'reason':'Tỉnh không sắp xếp; hai cá nhân được phân biệt bằng quyết định và chức vụ cụ thể.'}},
  'C5':{'status':'PASS','evidence':{'question':'Ai là Chủ tịch UBND tỉnh Quảng Ninh tại hết ngày 31/12/2025?','answer':'Bùi Văn Khắng','urls':[qns[-1]],'reason':'Chức danh Chủ tịch của một UBND tỉnh là đơn trị; nguồn cơ quan tỉnh ngày 31/12 ghi người giữ chức.'}}},
 'S7-09B-F1-JPN2025-VENUE':{'C2':{'status':'PASS','evidence':{'subject_qid':'Q128426003','property':'P276','object_qid':'Q174170','revision_id':rev['revid'],'revision_timestamp':rev['timestamp'],'revision_url':'https://www.wikidata.org/w/index.php?oldid=2281058729','all_property_ids':sorted(claims),'result':'P276 không hiện diện trong revision; không có property địa điểm cụ thể tương đương trong các claim của item tại revision; P17 chỉ là quốc gia Nhật Bản.','event_date':'2025-04-06','official_result_url':'https://www.formula1.com/en/results/2025/races/1256/japan/race-result','cache_sha256':sha(cachepath),'limitations':'Kết luận statement trên revision của item đã định danh; không đồng nghĩa công chúng chưa biết địa điểm dự kiến trước T1.'}}},
 'S2-03A-UPD-CAOBANG-CHUTICH':{'C1':{'status':'PASS','evidence':{'url':'https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm','location':'đoạn QĐ 1259 và 1257','reason':'Nguồn Chính phủ công bố quyết định phê chuẩn ông Lê Hải Hòa và miễn nhiệm ông Hoàng Xuân Ánh ngày 24/06/2025; bản ký số chưa thu được.'}}},
 's4-05b-foreign-001':{'C1':{'status':'PASS','evidence':{'url':'https://xaydungchinhsach.chinhphu.vn/thu-tuong-trao-quyet-dinh-bo-nhiem-2-pho-thu-tuong-3-bo-truong-119251025121401334.htm','location':'phần trao quyết định bổ nhiệm 3 Bộ trưởng','reason':'Chính phủ công bố quyết định của Chủ tịch nước bổ nhiệm ông Lê Hoài Trung làm Bộ trưởng Ngoại giao ngày 25/10/2025.'}}}}
# A checkpoint consists of committed records, not only a counter. It can be resumed.
cp=P/'committed_reviews.jsonl';state=P/'checkpoint.json'
if cp.exists():
 meta=json.loads(state.read_text(encoding='utf8'));assert meta['input_sha256']==sourcehash
 committed=load(cp)
else:
 committed=[]
 state.write_text(json.dumps({'input_sha256':sourcehash,'completed_records':0},ensure_ascii=False),encoding='utf8')
done={(x['fact_id'],x['source_id']) for x in committed}; assert len(done)==len(committed)
for r in prior:
 key=(r['fact_id'],r['source_id'])
 if key in done:continue
 f=r['fact_id'];old=r['verdict']; changed=[]
 if f in updates:
  for k,v in updates[f].items():
   previous=r['conditions'][k]['status']
   if previous!=v['status']:changed.append({'condition':k,'old':previous,'new':v['status']})
   r['conditions'][k]=v
  vals=[x['status'] for x in r['conditions'].values()]
  r['verdict']='FAIL' if 'FAIL' in vals else 'UNVERIFIED' if 'UNKNOWN' in vals else 'PASS'
  r['missing_evidence']=[{'condition':k,'evidence':v.get('evidence')} for k,v in r['conditions'].items() if v['status']=='UNKNOWN']
 r['resolution_run']={'input_verdict':old,'condition_changes':changed,'independently_examined_this_run':f in updates or f=='S7-09B-F1-JPN2025-DATE','checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'human_verified':False}
 if f=='S7-09B-F1-JPN2025-DATE':
  r['resolution_run']['finding']='Revision T1 có P580=04/04 và P582=06/04; P585 vắng. Chưa phân xử tương đương ngày kết thúc lịch dự kiến và ngày đua thực tế.'
 with cp.open('a',encoding='utf8',newline='\n') as out:
  out.write(json.dumps(r,ensure_ascii=False)+'\n');out.flush();os.fsync(out.fileno())
 committed.append(r);done.add(key)
 t=P/'checkpoint.tmp';t.write_text(json.dumps({'input_sha256':sourcehash,'completed_records':len(committed),'last_key':list(key)},ensure_ascii=False),encoding='utf8');os.replace(t,state)
savej('sample_reviews_updated.jsonl',committed)
changes=[{'fact_id':x['fact_id'],'source_id':x['source_id'],'old_verdict':x['resolution_run']['input_verdict'],'new_verdict':x['verdict'],'condition_changes':x['resolution_run']['condition_changes']} for x in committed if x['verdict']!=x['resolution_run']['input_verdict']]
savej('verdict_changes.jsonl',changes);savej('execution_log.jsonl',[{'fact_id':x['fact_id'],'source_id':x['source_id'],**x['resolution_run']} for x in committed])
savej('identity_evidence.jsonl',[{'fact_id':x['fact_id'],'source_id':x['source_id'],'C4':x['conditions']['C4'],'reviewed_independently_this_run':x['fact_id'] in updates} for x in committed if x['source_id'] in ('1','2') or x['fact_id']=='S2-03A-UPD-QUANGNINH-CHUTICH'])
savej('wikidata_history_evidence.jsonl',[{'qid':'Q128426003','revision_id':rev['revid'],'timestamp':rev['timestamp'],'claims':claims,'revision_url':'https://www.wikidata.org/w/index.php?oldid=2281058729','cache_file':str(cachepath),'cache_sha256':sha(cachepath),'new_revision_query_this_run':False,'venue_result':'P276 absent; no specific-location equivalent among this revision claims','date_result':'P585 absent; P582 matches day but event-weekend vs race-day meaning unresolved'}])
candidates=[x for x in load(BASE/'candidate_facts.jsonl') if x['label']=='Updated'];assert len(candidates)==4
sampleby=collections.defaultdict(list)
for x in committed:
 if x['label']=='Updated':sampleby[x['fact_id']].append(x)
savej('updated_fact_verification.jsonl',[{'fact_id':f['fact_id'],'source_ids':f['source_ids'],'subject':f['subject'],'relation':f['relation'],'old_value':f['old_value'],'new_value':f['object'],'effective_date':f['effective_date'],'intermediate_values':f['intermediate_values'],'sample_attributions':sampleby[f['fact_id']],'status':'PASS' if any(x['verdict']=='PASS' for x in sampleby[f['fact_id']]) else 'UNVERIFIED','new_endpoint_links':{'cao_bang':'https://quochoi.vn/pages/tim-kiem.aspx?ItemID=97758','quang_ninh_chair':qns[-1],'quang_ninh_secretary':'https://www.quangninh.gov.vn/Trang/ChiTietTinTuc.aspx?nid=161673','foreign':'https://xaydungchinhsach.chinhphu.vn/thu-tuong-trao-quyet-dinh-bo-nhiem-2-pho-thu-tuong-3-bo-truong-119251025121401334.htm'}} for f in candidates])
save('temporary_entity_registry.json',registry)
counter=collections.Counter(x['verdict'] for x in committed);unknown=collections.Counter(k for x in committed for k,v in x['conditions'].items() if v['status']=='UNKNOWN')
save('run_statistics.json',{'records':len(committed),'verdicts':dict(counter),'unknown':dict(unknown),'verdict_changes':len(changes),'independent_sample_attributions':sum(x['resolution_run']['independently_examined_this_run'] for x in committed),'new_wikidata_revision_count':0,'reused_t1_revision':rev['revid']})
print(json.dumps(json.loads((P/'run_statistics.json').read_text(encoding='utf8')),ensure_ascii=False))
