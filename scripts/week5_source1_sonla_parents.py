"""Stage evidence-backed unchanged-commune parent candidates without changing prior runs."""
import pathlib,json,copy,hashlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
with (P/'working_candidate_facts.jsonl').open(encoding='utf8') as f:base=[r for r in (json.loads(x) for x in f) if r['fact_id'] not in {'S1-1681-UPD-MUONGLEO-PARENT','S1-1681-UPD-NGOCCHIEN-PARENT','S1-1681-UPD-PHIENGKHOAI-PARENT'}]
template=next(x for x in base if x['fact_id']=='S1-1681-UPD-MUONGLAN-PARENT')
rows=[
 ('MUONGLEO','Mường Lèo','Sốp Cộp','https://congan.sonla.gov.vn/cong-an-tinh-son-la-cang-minh-ho-tro-nhan-dan-di-chuyen-tai-san-trong-mua-bao/?print=print','https://congbao.sonla.gov.vn/congbao.nsf/D76279AC5F1F872347258D71002A4F0B/%24file/NQ%2037.ML_signed.pdf#page=1'),
 ('NGOCCHIEN','Ngọc Chiến','Mường La','https://nongthonmoi.sonla.gov.vn/index.php?act=view&id=1377&module=news','https://congbao.sonla.gov.vn/congbao.nsf/4A3D46B0233CAD0C47258D0900296BBE/%24file/QD%202289_signed.pdf#page=1'),
 ('PHIENGKHOAI','Phiêng Khoài','Yên Châu','https://thongtindoingoai.sonla.gov.vn/content-326-yen-chau-xay-dung-ban-du-lich-gan-voi-net-van-hoa-dong-bao-dan-toc-thai.html','https://congbao.sonla.gov.vn/congbao.nsf/ThuocTinh?ParentUNID=7A6499608C4E259147258D770012EB02&openForm=')]
out=[]; existing={x['fact_id'] for x in base}
for slug,name,district,oldurl,newurl in rows:
 fid='S1-1681-UPD-'+slug+'-PARENT';subject='xã '+name+' (Sơn La; không sắp xếp)'
 assert fid not in existing
 assert not any(x.get('subject')==subject and x.get('relation')=='thuộc cấp hành chính trực tiếp' for x in base)
 r=copy.deepcopy(template);r['fact_id']=fid;r['subject']=subject;r['old_value']='huyện '+district;r['subject_qid']=None;r['object_qid']=None;r['in_sample']=False;r['check_result']='UNVERIFIED';r['fail_reason']=None;r['access_date']='2026-12-13';r['checks_by_source']={}
 r['original_fact']={'old_parent_evidence_url':oldurl,'new_context_url':newurl,'resolution':'1681/NQ-UBTVQH15 Điều 1 khoản 69','law':'https://xaydungchinhsach.chinhphu.vn/toan-van-luat-so-72-2025-qh15-to-chuc-chinh-quyen-dia-phuong-119250618161434371.htm','operation_date':'2025-07-01','resolution_effective_date':'2025-06-16','status':'UNVERIFIED; chính xác trạng thái T1/T2, giá trị trung gian, QID và dedup cần xác minh độc lập'}
 r['provenance']=[{'source':'signed_resolution','path':'data/week5/runs/prompt02a_20261208/signed_resolutions/1681.pdf','article':1,'clause':69,'page':5},{'source':'old_parent_context','url':oldurl},{'source':'new_local_context','url':newurl},{'source':'two_tier_law','url':r['original_fact']['law']}];out.append(r)
p=P/'source1_sonla_parent_candidates.jsonl';p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print(json.dumps({'new_candidates':len(out),'verdict':'UNVERIFIED','sha256':hashlib.sha256(p.read_bytes()).hexdigest()},ensure_ascii=False))