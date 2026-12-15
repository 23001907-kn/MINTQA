import pathlib,json,shutil,hashlib,os
B=pathlib.Path('data/week5/runs/week5_requirements_closure_20261212'); P=pathlib.Path('data/week5/runs/week5_targeted_completion_20261212');P.mkdir(exist_ok=False)
for n in ['summary.py','base_summary.py','render_report.py','benchmark_gaps.json','popularity_results.jsonl','sample_reviews_updated.jsonl']:
 shutil.copy2(B/n,P/n)
law='https://xaydungchinhsach.chinhphu.vn/toan-van-luat-so-72-2025-qh15-to-chuc-chinh-quyen-dia-phuong-119250618161434371.htm'
entries=[
 {'fact_id':'S1-1681-UPD-MUONGLAN-PARENT','subject':'xã Mường Lạn (Sơn La; không sắp xếp)','object':'tỉnh Sơn La','old_value':'huyện Sốp Cộp','resolution':'1681','clause':69,'page':5,'old_source':'https://data.sonla.gov.vn/iframe/detail_data/phan-loai-ban-tren-dia-ban-huyen-sop-cop','new_source':'https://data.sonla.gov.vn/detail_data/du-an-dau-tu-xay-dung-bql-nong-nghiep-va-phat-trien-nong-thon?page=13&page=14','quote':'07 xã không thực hiện sắp xếp là các xã Mường Lạn, Phiêng Khoài, Suối Tọ, Ngọc Chiến, Tân Yên, Mường Bám, Mường Lèo.','temp':'VN-NEW-993001'},
 {'fact_id':'S1-1655-UPD-HOTHIKY-PARENT','subject':'xã Hồ Thị Kỷ (Cà Mau; không sắp xếp)','object':'tỉnh Cà Mau','old_value':'huyện Thới Bình','resolution':'1655','clause':64,'page':6,'old_source':'https://hothiky.camau.gov.vn/gioi-thieu-chung/gioi-thieu-chung-103949','new_source':'https://hothiky.camau.gov.vn/tiep-cong-dan','quote':'01 xã không thực hiện sắp xếp là xã Hồ Thị Kỷ.','temp':'VN-NEW-993002'}]
out=[]
for e in entries:
 n=e['resolution']; f={'fact_id':e['fact_id'],'source_id':'1','source_ids':['1'],'domain':'hành chính','label':'Updated','subject':e['subject'],'subject_qid':None,'relation':'thuộc cấp hành chính trực tiếp','object':e['object'],'object_qid':None,'old_value':e['old_value'],'intermediate_values':None,'effective_date':'2025-07-01','passed_date':'2025-06-16','doc_url':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45107/56815-1-801-802.pdf#page=16' if n=='1655' else 'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-so-1681-nq-ubtvqh15-sap-xep-cac-dvhc-cap-xa-cua-tinh-son-la-nam-2025-119250616213654219.htm','quote':e['quote'],'access_date':'2026-12-12','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'checks_by_source':{},'input_universe':'targeted source1 supplementary extraction; not in frozen sample','original_fact':{'subject_temp_id':e['temp'],'is_wikidata_qid':False,'evidence':e,'law':law,'operation_date':'2025-07-01','resolution_effective_date':'2025-06-16','caveat':'Nghị quyết xác nhận xã không sắp xếp; nguồn cũ cho huyện, Luật 72 quy định kết thúc hoạt động cấp huyện 01/07. Cần kiểm tra độc lập trạng thái cuối T2, thay đổi trung gian, QID và dedup ngữ nghĩa.'},'provenance':[{'source':'signed_resolution','path':str(B.parent/'prompt02a_20261208'/'signed_resolutions'/(n+'.pdf')),'article':1,'clause':e['clause'],'page':e['page']},{'source':'official_old_parent','url':e['old_source']},{'source':'official_two_tier_law','url':law},{'source':'official_current_context','url':e['new_source']}]};out.append(f)
with (P/'candidate_facts.jsonl').open('w',encoding='utf8',newline='\n') as dst, (B/'candidate_facts.jsonl').open(encoding='utf8') as src:
 shutil.copyfileobj(src,dst)
 for x in out:dst.write(json.dumps(x,ensure_ascii=False)+'\n')
fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
with (P/'candidate_facts_20_fields.jsonl').open('w',encoding='utf8',newline='\n') as dst,(B/'candidate_facts_20_fields.jsonl').open(encoding='utf8') as src:
 shutil.copyfileobj(src,dst)
 for x in out:dst.write(json.dumps({k:x.get(k) for k in fields},ensure_ascii=False)+'\n')
(P/'source1_new_updated.jsonl').write_text(''.join(json.dumps({'fact':x},ensure_ascii=False)+'\n' for x in out),encoding='utf8')
s=(P/'summary.py').read_text(encoding='utf8')
s=s.replace("raw={i:base.read(p) for i,p in base.U.items()};z=base.compute(facts,raw)","raw={i:base.read(p) for i,p in base.U.items()};raw[1].extend(base.read(P/'source1_new_updated.jsonl'));z=base.compute(facts,raw)")
s=s.replace("'Nguon 1: audit 34 van ban la lien ket theo ma ID, can doi chieu nguon.'","'Nguon 1: them 2 Updated tam; 34 van ban chua kiem ke day du.'")
s=s.replace("'Bieu bang va bang chung: summary.json va sample_reviews_updated.jsonl.'","'Bieu bang va bang chung: summary.json va sample_reviews_updated.jsonl.'")
(P/'summary.py').write_text(s,encoding='utf8')
print(json.dumps({'new_facts':len(out),'ids':[x['fact_id'] for x in out]}))
