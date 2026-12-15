import json, pathlib, collections, hashlib, unicodedata, re, shutil
W=pathlib.Path('data/week5'); O=W/'work/task13_execution_20261214'; D=W/'delivery_current'; S=O/'stage'
if S.exists(): raise SystemExit('stage exists; preserve')
# Verified against signed NQ 1656 pages 3-8, including page breaks at 17, 33 and 47.
manual={
17:'phường Vĩnh Hưng=p|phường Lĩnh Nam=r|phường Thanh Trì=r|phường Vĩnh Tuy=r',
20:'phường Hoàng Liệt=p|thị trấn Văn Điển=p|xã Tam Hiệp (huyện Thanh Trì)=p|xã Thanh Liệt=p|phường Đại Kim=a',
22:'phường Nhân Chính=p|phường Thanh Xuân Bắc=p|phường Thanh Xuân Trung=p|phường Thượng Đình=p|phường Trung Hòa=p|phường Trung Văn=p',
23:'phường Hạ Đình=p|phường Khương Đình=p|phường Khương Trung=p|phường Đại Kim=a|xã Tân Triều=a|phường Thanh Xuân Trung=r|phường Thượng Đình=r',
25:'phường Dịch Vọng=p|phường Dịch Vọng Hậu=p|phường Quan Hoa=p|phường Mỹ Đình 1=p|phường Mỹ Đình 2=p|phường Yên Hòa=p',
26:'phường Nghĩa Tân=w|phường Cổ Nhuế 1=p|phường Mai Dịch=p|phường Nghĩa Đô=p|phường Xuân La=p|phường Xuân Tảo=p|phường Dịch Vọng=r|phường Dịch Vọng Hậu=r|phường Quan Hoa=r',
27:'phường Mễ Trì=p|phường Nhân Chính=p|phường Trung Hòa=p|phường Yên Hòa=r',
28:'phường Bưởi=w|phường Phú Thượng=p|phường Xuân La=p|phường Nhật Tân=r|phường Quảng An=r|phường Tứ Liên=r|phường Yên Phụ=r|phường Nghĩa Đô=r|phường Thụy Khuê=r',
29:'phường Đông Ngạc=p|phường Xuân La=p|phường Xuân Đỉnh=p|phường Xuân Tảo=p|phường Phú Thượng=r',
31:'phường Phú Diễn=w|phường Cổ Nhuế 1=p|phường Mai Dịch=p|phường Phúc Diễn=p',
33:'phường Đức Thắng=w|phường Cổ Nhuế 2=p|phường Thụy Phương=p|phường Minh Khai (quận Bắc Từ Liêm)=a|phường Đông Ngạc=r|phường Xuân Đỉnh=r',
34:'phường Liên Mạc=w|phường Thượng Cát=w|phường Minh Khai (quận Bắc Từ Liêm)=a|phường Tây Tựu=a|phường Cổ Nhuế 2=r|phường Thụy Phương=r',
35:'phường Cầu Diễn=w|phường Mễ Trì=p|phường Phú Đô=p|phường Mai Dịch=r|phường Mỹ Đình 1=r|phường Mỹ Đình 2=r',
37:'phường Đại Mỗ=p|phường Dương Nội=p|xã An Khánh=p|phường Tây Mỗ=r',
38:'phường Dương Nội=p|phường Đại Mỗ=p|phường Mộ Lao=p|phường Mễ Trì=r|phường Nhân Chính=r|phường Trung Hòa=r|phường Phú Đô=r|phường Trung Văn=r',
40:'phường Ngọc Lâm=w|phường Đức Giang=p|phường Gia Thụy=p|phường Thượng Thanh=p|phường Phúc Đồng=a|phường Ngọc Thụy=r|phường Bồ Đề=r|phường Long Biên=r',
41:'phường Giang Biên=p|phường Phúc Đồng=p|phường Việt Hưng=p|phường Phúc Lợi=a|phường Gia Thụy=r|phường Đức Giang=r|phường Thượng Thanh=r',
43:'phường Phúc La=w|phường Vạn Phúc=w|phường Quang Trung (quận Hà Đông)=p|phường Đại Mỗ=p|phường Hà Cầu=p|phường La Khê=p|phường Văn Quán=p|xã Tân Triều=p|phường Mộ Lao=r',
45:'phường Đồng Mai=p|phường Yên Nghĩa=r',
46:'phường Phú Lãm=w|phường Kiến Hưng=p|phường Phú Lương=p|xã Cự Khê=p|xã Hữu Hòa=p',
47:'phường Kiến Hưng=p|phường Phú Lương=p|phường Quang Trung (quận Hà Đông)=r|phường Hà Cầu=r|phường Phú La=r',
49:'phường Biên Giang=w|thị trấn Chúc Sơn=w|xã Đại Yên=w|xã Ngọc Hòa=w|xã Phụng Châu=w|xã Tiên Phương=w|xã Thuỵ Hương=w|phường Đồng Mai=r',
50:'phường Ngô Quyền=w|phường Phú Thịnh=w|phường Viên Sơn=w|xã Đường Lâm=w|phường Trung Hưng=p|phường Sơn Lộc=p|xã Thanh Mỹ=p',
51:'phường Xuân Khanh=w|phường Trung Sơn Trầm=w|xã Xuân Sơn=w|phường Trung Hưng=r|phường Sơn Lộc=r|xã Thanh Mỹ=r'}
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
flags=read(W/'work/task1_semantic_scan_20261213/classifications.jsonl'); facts=read(D/'candidate_facts_20_fields.jsonl'); parent={x['fact_id']:x for x in facts}; ids={x['fact_id'] for x in facts}
expected={k:[tuple(y.rsplit('=',1)) for y in v.split('|')] for k,v in manual.items()}
norm=lambda s:' '.join(unicodedata.normalize('NFC',s).casefold().split()).replace('hoà','hòa').replace('thuỵ','thụy')
scopes={'p':'partial','a':'partial','r':'remainder','w':'whole'}
by=collections.defaultdict(list)
for x in flags:
 if x['resolution']=='1656' and x['clause'] in manual and x['classification']=='UNRESOLVED':by[x['clause']].append(x)
for k,v in expected.items():
 assert [(norm(x['object_candidate']),x['scope_candidate']) for x in by[k]]==[(norm(n),scopes[s]) for n,s in v],(k,by[k],v)
signed=W/'runs/prompt02a_20261208/signed_resolutions/1656.pdf'; signedsha=hashlib.sha256(signed.read_bytes()).hexdigest(); new=[];ev=[];idx=collections.Counter(); conflicts=[]
# Only exact-name collisions are excluded; semantic identity/alias dedup remains pending.
def plain(s):
 s=re.sub(r'\s*\([^)]*\)','',s or '');s=unicodedata.normalize('NFD',s.casefold());return ' '.join(''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d').split())
lookup=collections.defaultdict(list)
for f in facts:
 if f['relation']=='hình thành từ':lookup[(plain(f['subject']),plain(f['object']))].append(f['fact_id'])
for cl,vals in expected.items():
 for row,(name,scope) in zip(by[cl],vals):
  par=parent['S1-1656-%03d-parent'%cl]; collisions=lookup[(plain(par['subject']),plain(name))]
  if collisions:
   conflicts.append({'clause':cl,'object':name,'possible_existing_ids':collisions});continue
  idx[cl]+=1;fid=f'S1-1656-{cl:03d}-origin-exec14-{idx[cl]:02d}';assert fid not in ids
  f={'fact_id':fid,'source_id':'1','domain':'hành chính','relation':'hình thành từ','label':'New','subject':par['subject'],'subject_qid':None,'object':name+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'effective_date':None,'passed_date':par['passed_date'],'doc_url':par['doc_url'],'intermediate_values':[],'quote':' '.join(row['official_clause_text'].split()),'access_date':None,'label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':{'1':'Trích từ khoản ký số; chưa xác minh QID, tiêu chí New, ngày hiệu lực fact và trùng ngữ nghĩa.'}}
  page=3 if cl==17 else 4 if cl in (20,22,23) else 5 if cl<=32 else 6 if cl<=39 else 7 if cl<=47 else 8
  pages=[3,4] if cl==17 else [5,6] if cl==33 else [7,8] if cl==47 else [page]
  evidence={'fact_id':fid,'resolution':'1656/NQ-UBTVQH15','article':1,'clause':cl,'signed_pdf':str(signed),'signed_pdf_pages':pages,'signed_pdf_sha256':signedsha,'gazette':row['official_gazette_file'],'gazette_sha256':row['official_gazette_pdf_sha256'],'quote':f['quote'],'scope':{'p':'một phần diện tích và dân số','a':'một phần diện tích, không khẳng định dân số','r':'phần còn lại','w':'toàn bộ diện tích và dân số'}[scope],'status':'provisional_relation_extracted; semantic dedup pending','identity':'old/new distinguished by clause, real QID pending','source_url':f['doc_url']}
  new.append(f);ev.append(evidence)
assert len(new)+len(conflicts)==sum(map(len,expected.values()))
S.mkdir();[shutil.copy2(D/n,S/n) for n in ['summary.py','popularity_results.jsonl']]
(S/'candidate_facts_20_fields.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in facts+new),encoding='utf8')
(O/'new_candidates.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in new),encoding='utf8')
(O/'evidence.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in ev),encoding='utf8')
(O/'possible_collisions.json').write_text(json.dumps(conflicts,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'reviewed_relations':len(new)+len(conflicts),'added_provisional':len(new),'possible_collisions':len(conflicts),'clauses':len(expected),'scope':dict(collections.Counter(x['scope'] for x in ev))},ensure_ascii=False))
