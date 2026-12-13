"""Source 3 review supplement; write exclusively to a fresh run."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.week5_pipeline import Fact,deduplicate
R=Path(__file__).resolve().parents[1]; B=R/'data/week5'; OUT=B/'runs/prompt04b_20261208'; PRE=B/'runs/prompt04a_20261208'
P=[PRE/'new_candidates.jsonl',PRE/'organization_review.jsonl',PRE/'agency_inventory.jsonl',PRE/'manifest.json',R/'scripts/week5_source3_04a.py',R/'tests/test_week5_source3_04a.py',R/'MINTQA-VI - tuần 5.pdf',R/'DINH_HUONG_MINTQA_VI.md']
S='https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/10/6378-tcbc.pdf#page=62'
N='https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-176-2025-qh15-ve-co-cau-to-chuc-cua-chinh-phu-nhiem-ky-quoc-hoi-khoa-xv-119250219181918532.htm'
G=[('Bộ Tài chính',['Bộ Tài chính','Bộ Kế hoạch và Đầu tư'],'29/2025/NĐ-CP','2025-02-24','https://vanban.chinhphu.vn/?classid=1&docid=212957&pageid=27160&typegroupid=4','Văn bản ký số chưa mở được; cần đối chiếu nội dung và chức năng chuyển ra.'),('Bộ Xây dựng',['Bộ Xây dựng','Bộ Giao thông vận tải'],'33/2025/NĐ-CP','2025-02-25','https://vanban.chinhphu.vn/?classid=1&docid=212955&orggroupid=2&pageid=27160','Văn bản ký số chưa mở được; cần đối chiếu nội dung và sửa đổi 2025.'),('Bộ Nông nghiệp và Môi trường',['Bộ Nông nghiệp và Phát triển nông thôn','Bộ Tài nguyên và Môi trường'],'35/2025/NĐ-CP','2025-02-25','https://vanban.chinhphu.vn/?classid=1&docid=212980&pageid=27160','Điều khoản gốc hợp nhất và sửa đổi 2025 cần đối chiếu; giữ hai ID 04A.'),('Bộ Khoa học và Công nghệ',['Bộ Khoa học và Công nghệ','Bộ Thông tin và Truyền thông'],'55/2025/NĐ-CP','2025-03-02','https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-55-2025-nd-cp-ve-chuc-nang-nhiem-vu-va-co-cau-to-chuc-cua-bo-khoa-hoc-va-cong-nghe-119250303161514429.htm','Thay thế 28/2023 và 48/2022; xem chuyển giao báo chí, xuất bản.'),('Bộ Nội vụ',['Bộ Nội vụ','Bộ Lao động - Thương binh và Xã hội'],'25/2025/NĐ-CP','2025-02-21','https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-so-25-2025-nd-cp-quy-dinh-chuc-nang-nhiem-vu-quyen-han-cua-bo-noi-vu-119250226110813682.htm','Điều 4 khoản 2 thay thế hai nghị định cũ; một số chức năng chuyển bộ khác.')]
RECOVERED_QUOTES={1:'Bộ Kế hoạch và Đầu tư và Bộ Tài chính thành Bộ Tài chính',2:'Bộ Xây dựng và Bộ Giao thông vận tải thành Bộ Xây dựng',4:'Bộ Thông tin và Truyền thông và Bộ Khoa học và Công nghệ thành Bộ Khoa học và Công nghệ',5:'Bộ Lao động - Thương binh và Xã hội và Bộ Nội vụ thành Bộ Nội vụ'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]
def validate_recovered_quote(value):
 if not isinstance(value,str) or '?' in value or chr(0xfffd) in value or not any(ord(c)>127 for c in value):raise ValueError('invalid Vietnamese quote')
 return value
def write(p,rows):
 payload=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows)
 if [json.loads(line) for line in payload.splitlines()] != rows:raise ValueError('JSONL round-trip failed')
 p.write_text(payload,encoding='utf8')
 if p.read_text(encoding='utf8') != payload:raise ValueError('UTF-8 read-back mismatch')
def main():
 hashes={str(p.relative_to(R)):sha(p) for p in P}; prev=read(P[0]); assert len(prev)==2
 OUT.mkdir(parents=True,exist_ok=False); facts=[Fact.model_validate(x) for x in prev]; groups=[]
 for idx,(name,olds,doc,passed,url,missing) in enumerate(G,1):
  groups.append({'subject':name,'predecessors':olds,'status':'partially_verified','decision_reference':'121-KL/TW 24/01/2025, mục II.2.3 (Bộ Tư pháp trích dẫn)','decision_source_url':S,'decree':doc,'document_passed_date':passed,'decree_url':url,'document_effective_date':'2025-03-01','operation_date':'2025-03-01','fact_effective_date':None,'old_operation_end':'2025-02-28','old_operation_end_source':N,'reason':missing,'identity_status':'role_split_qid_pending','new_facts_this_run':0 if idx==3 else 2})
  if idx==3:continue
  for j,old in enumerate(olds,1):
   fid=f'S3-04B-{idx:02}-{j:02}'; quote=f'{name} hình thành từ {old}'
   source_quotes=[None,RECOVERED_QUOTES[1],RECOVERED_QUOTES[2],None,RECOVERED_QUOTES[4],RECOVERED_QUOTES[5]]
   facts.append(Fact(fact_id=fid,source_id='3',domain='tổ chức',label='New',subject=name,subject_qid=None,relation='hình thành từ',object=old,object_qid=None,old_value=None,intermediate_values=[],effective_date=None,passed_date=None,doc_url=S,quote=validate_recovered_quote(source_quotes[idx]),access_date='2026-12-08',label_source='official_doc',in_sample=None,check_result='not_checked',fail_reason=None,label_status='provisional',object_type='entity',original_row_id=fid,input_file='04b_primary_evidence',input_row=2+len(facts),provenance=[{'url':S,'source_kind':'Bộ Tư pháp thông cáo trích Kết luận 121-KL/TW','document_date':'2025-10-10','location':'chú thích 12, trang 62–63','source_text_note':quote,'subject_role_key':f'S3-G{idx}-AFTER','object_role_key':f'S3-G{idx}-BEFORE-{j}'},{'url':N,'source_kind':'nghị quyết','clause':'Điều 2','operation_date':'2025-03-01'},{'url':url,'source_kind':'nghị định','number':doc,'passed_date':passed,'effective_date':'2025-03-01'}],review_reasons=['legal_merger_implementation_direct_instrument_pending','role_identity_qid_pending','wikidata_t1_not_checked','fact_effective_date_unverified','cross_source_dedup_pending']))
 transfers=[{'from':'Bộ Nội vụ cũ','to':'Bộ Dân tộc và Tôn giáo','what':'quản lý nhà nước về tôn giáo','evidence_url':'https://hvctcand.edu.vn/khong-to-chuc-cong-an-cap-huyen-ket-luan-121-kl-tw-dong-y-khong-to-chuc-cong-an-cap-huyen-6298','document':'Kết luận 121-KL/TW mục II.2.3 được trích dẫn','document_effective_date':None,'event_date':None,'status':'relation_pending'}, {'from':'Bộ Thông tin và Truyền thông cũ','to':'Bộ Văn hóa, Thể thao và Du lịch','what':'các cục báo chí, phát thanh truyền hình, thông tin đối ngoại, thông tin cơ sở, xuất bản','evidence_url':'https://xaydungchinhsach.chinhphu.vn/bo-khoa-hoc-va-cong-nghe-cong-bo-cac-quyet-dinh-ve-cong-tac-to-chuc-can-bo-119250306202005361.htm','document':'thông tin công bố tổ chức sau hợp nhất','document_effective_date':None,'event_date':None,'status':'relation_pending'}, {'from':'Bộ Lao động - Thương binh và Xã hội cũ','to':'Bộ Giáo dục và Đào tạo','what':'giáo dục nghề nghiệp','evidence_url':'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-37-2025-nd-cp-quy-dinh-nhiem-vu-co-cau-to-chuc-cua-bo-giao-duc-va-dao-tao-119250228111553205.htm','document':'NĐ 37/2025 Điều 1, 4, 5','document_effective_date':'2025-03-01','event_date':None,'status':'relation_pending'}, {'from':'Bộ Lao động - Thương binh và Xã hội cũ','to':'Bộ Nội vụ','what':'quản lý lao động, tiền lương, bảo hiểm xã hội','evidence_url':G[4][4],'document':'NĐ 25/2025 Điều 1, Điều 2 khoản 11','document_effective_date':'2025-03-01','event_date':None,'status':'relation_pending'}, {'from':'cơ quan thuộc Chính phủ','to':'Bộ Tài chính','what':'Bảo hiểm xã hội Việt Nam','evidence_url':'https://xaydungchinhsach.chinhphu.vn/quyet-dinh-391-qd-btc-quy-dinh-chuc-nang-nhiem-vu-quyen-han-co-cau-to-chuc-cua-bao-hiem-xa-hoi-viet-nam-119250228221124793.htm','document':'Quyết định 391/QĐ-BTC','document_effective_date':'2025-03-01','event_date':None,'status':'relation_pending'}]
 qid_candidates=[{'role':'Bộ Nông nghiệp và Môi trường sau 2025','qid_candidate':'Q135267696','source_url':'https://www.wikidata.org/wiki/Q135267696','status':'candidate_not_verified'}, {'role':'Bộ Xây dựng; phân biệt trước/sau 2025','qid_candidate':'Q10743687','source_url':'https://www.wikidata.org/wiki/Q10743687','status':'candidate_role_mapping_pending'}]
 write(OUT/'qid_candidate_review.jsonl',qid_candidates)
 unique,stats=deduplicate(facts); assert len(facts)==10 and len(unique)==10
 write(OUT/'merger_group_review.jsonl',groups);write(OUT/'new_candidates_cumulative.jsonl',[f.model_dump(mode='json') for f in facts]);write(OUT/'new_dedup.jsonl',[f.model_dump(mode='json') for f in unique]);write(OUT/'transfer_review.jsonl',transfers)
 summary={'groups_partially_reviewed':len(groups),'new_04a_existing':len(prev),'new_04b_added':len(facts)-len(prev),'new_total_raw':len(facts),'new_safe_dedup':len(unique),'new_both_qid_verified':0,'new_fact_effective_date_verified':0,'new_wikidata_temporal_verified':0,'new_provisional':len(facts),'transfers_review_rows':len(transfers),'updated_provisional':0,'updated_verified':0,'relation_pending':len(transfers),'transfer_effective_date_unverified':sum(x['event_date'] is None for x in transfers),'dedup':stats,'input_sha256':hashes,'limitations':'5 groups have source references, not full reading of six legal texts or complete pre/post comparison; 2025 late amendments unreviewed; 5 transfer rows, not full scope.'}
 (OUT/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');assert all(sha(R/p)==h for p,h in hashes.items());print(json.dumps(summary,ensure_ascii=True))


def audit_04c():
 from collections import Counter
 from datetime import datetime,timezone
 prev=B/'runs/prompt04b_20261208'; out=B/'runs/prompt04c_20261209'
 paths=[prev/'new_candidates_cumulative.jsonl',prev/'merger_group_review.jsonl',prev/'transfer_review.jsonl',prev/'manifest.json',B/'runs/prompt04a_20261208/agency_inventory.jsonl',R/'MINTQA-VI - tuần 5.pdf',R/'DINH_HUONG_MINTQA_VI.md']
 hashes={str(p.relative_to(R)):sha(p) for p in paths}
 existing=read(paths[0]); assert len({f['fact_id'] for f in existing})==len(existing)
 out.mkdir(parents=True,exist_ok=False)
 assessments=[]
 for f in existing:
  corrupted='?' in (f.get('quote') or '')
  assessments.append({'fact_id':f['fact_id'],'subject':f['subject'],'relation':f['relation'],'object':f['object'],'source_status':'source_partially_verified','identity_status':'identity_pending','qid_status':'both_unverified','wikidata_t1_status':'not_checked','benchmark_label_status':'provisional','fact_effective_date':None,'source_url':f['doc_url'],'source_location':'Thông cáo 6378/TCBC-BTP chú thích 12, trang 62–63' if f['fact_id'].startswith('S3-04B') else 'Báo Chính phủ, mô tả thành lập','issue':'Nguồn nêu chủ trương/thuật lại; chưa đối chiếu trực tiếp văn bản pháp lý thực hiện và định danh vai trò.','original_quote_corrupted':corrupted,'quote_status':'invalid_encoding' if corrupted else 'source_recheck_pending'})
 old=read(paths[2]); reviews=[]
 for index,x in enumerate(old,1):
  reviews.append({'id':f'TRANSFER-04B-{index}','source_record':x,'evidence_status':'partial','updated_status':'relation_pending','fact_effective_date':None,'reason':'Chưa chứng minh đầy đủ chuyển giao, cùng chủ thể và quan hệ đơn trị tại hai mốc.'})
 reviews.append({'id':'TRANSFER-04C-01','from':'Bộ Lao động - Thương binh và Xã hội cũ','to':'Bộ Y tế','what':'Cục Bảo trợ xã hội; Cục Phòng, chống tệ nạn xã hội','source_url':'https://xaydungchinhsach.chinhphu.vn/danh-sach-cac-co-quan-don-vi-thuoc-va-truc-thuoc-bo-y-te-thay-doi-ten-co-cau-to-chuc-119250317153708606.htm','source_kind':'thông báo Bộ Y tế được Báo Chính phủ đăng','evidence_status':'explicit_organizational_report','updated_status':'relation_pending','fact_effective_date':None,'reason':'Có thông tin hợp nhất đơn vị; cần văn bản chuyển giao trực tiếp, ngày fact và tính đơn trị.'})
 inventory=read(paths[4]); t2=[x for x in inventory if x['moment']=='T2'];assert len(t2)==17
 coverage=[]
 detailed={'Bộ Nội vụ':'Đọc NĐ 25 Điều 1–4 HTML; cần văn bản T1 và sửa đổi.','Bộ Giáo dục và Đào tạo':'Đọc NĐ 37 Điều 1–5 HTML; chưa so sánh NĐ 86/2022.','Bộ Y tế':'Đọc nội dung NĐ 42 bản ký số; chưa đối chiếu NĐ 95/2022 và sửa đổi toàn bộ.','Bộ Tài chính':'Đã đọc một phần NĐ 166 Điều 1; chưa đọc đầy đủ NĐ 29 và văn bản T1.','Bộ Xây dựng':'Nhận diện NĐ 109 và 193 sửa NĐ 33; chưa đọc toàn bộ NĐ 33 và so sánh T1.','Bộ Nông nghiệp và Môi trường':'Mới có chứng cứ NĐ 35 và chức năng tổng quát; chưa đọc toàn văn bản gốc.','Bộ Dân tộc và Tôn giáo':'Đã nhận diện NĐ 41 và NĐ 66/2022; chưa đọc đủ toàn văn và chuyển giao.','Bộ Khoa học và Công nghệ':'Đã xem thông tin NĐ 55 và văn bản cũ bị thay thế; chưa đọc đủ văn bản gốc.','Bộ Văn hóa, Thể thao và Du lịch':'Đã xem chức năng báo chí theo NĐ 43; chưa đọc đủ văn bản trước/sau.'}
 for unit in t2:
  n=unit['name']; coverage.append({'name':n,'type':unit['type'],'review_status':'partial' if n in detailed else 'not_researched','scope':detailed.get(n,'Mới đối chiếu tên tại Điều 1 NQ 176; chưa kiểm tra nghị định chức năng T1/T2 và sửa đổi 2025.'),'amendments_checked_to_t2':False,'identity_status':'pending','conclusion':'not_complete'})
 docs=[{'document':'25/2025/NĐ-CP','status':'read_html','scope':'Điều 1–4, chức năng, cơ cấu, thay thế 62/2022 và 63/2022','old':'62/2022, 63/2022; chưa so sánh đầy đủ','amendments':'chưa rà đủ','url':'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-so-25-2025-nd-cp-quy-dinh-chuc-nang-nhiem-vu-quyen-han-cua-bo-noi-vu-119250226110813682.htm'},{'document':'29/2025/NĐ-CP','status':'partial','scope':'chưa đọc đầy đủ bản gốc','old':'chưa đọc','amendments':'166/2025 Điều 1, bổ sung 29/2025; chưa rà toàn bộ','url':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/7/45314/57221-1-863-864.pdf#page=48'},{'document':'33/2025/NĐ-CP','status':'partial','scope':'chưa đọc đầy đủ bản gốc','old':'52/2022, 56/2022 chưa đọc đủ','amendments':'109/2025 điều 4 khoản 4; 193/2025 bãi bỏ điểm b khoản 12 Điều 2; cần rà tiếp','url':'https://vbpl.moj.gov.vn/binhduong/Pages/vbpq-toanvan.aspx?ItemID=177754'},{'document':'35/2025/NĐ-CP','status':'partial','scope':'mới thông tin chức năng và thay thế 68/2022, 105/2022','old':'68/2022 và 105/2022 chưa đọc','amendments':'109/2025 về thanh tra, chưa rà hết','url':'https://xaydungchinhsach.chinhphu.vn/co-cau-to-chuc-moi-cua-bo-nong-nghiep-va-moi-truong-tu-1-3-2025-119250301070610666.htm'},{'document':'41/2025/NĐ-CP','status':'partial','scope':'chức năng tín ngưỡng tôn giáo, thay thế 66/2022, bãi bỏ khoản 14 Điều 2 NĐ 63/2022','old':'66/2022, 63/2022 chưa đọc đủ','amendments':'114/2025 cần rà nội dung','url':'https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-41-2025-nd-cp-quy-dinh-nhiem-vu-co-cau-to-chuc-cua-bo-dan-toc-va-ton-giao-11925022712001723.htm'},{'document':'55/2025/NĐ-CP','status':'partial','scope':'điều khoản hiệu lực thay thế 28/2023, 48/2022; chưa đọc đủ bản gốc','old':'28/2023, 48/2022 chưa so sánh đủ','amendments':'chưa rà đủ','url':'https://xaydungchinhsach.chinhphu.vn/nghi-dinh-so-55-2025-nd-cp-ve-chuc-nang-nhiem-vu-va-co-cau-to-chuc-cua-bo-khoa-hoc-va-cong-nghe-119250303161514429.htm'},{'document':'37/2025/NĐ-CP','status':'read_html','scope':'Điều 1–5, chức năng giáo dục nghề nghiệp, điều khoản chuyển tiếp và hiệu lực','old':'86/2022 chưa so sánh đủ','amendments':'chưa rà đủ','url':'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-37-2025-nd-cp-quy-dinh-nhiem-vu-co-cau-to-chuc-cua-bo-giao-duc-va-dao-tao-119250228111553205.htm'},{'document':'42/2025/NĐ-CP','status':'read_signed_pdf','scope':'Điều 1–4, chức năng bảo trợ xã hội, cơ cấu, hiệu lực','old':'95/2022 chưa so sánh đủ','amendments':'109/2025 về thanh tra; chưa rà hết','url':'https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/3/42-nd-cp.signed.pdf'},{'document':'43/2025/NĐ-CP','status':'partial','scope':'đã xem chức năng báo chí, chưa đọc toàn bộ','old':'01/2023 chưa so sánh đủ','amendments':'109/2025 về thanh tra; chưa rà hết','url':'https://xaydungchinhsach.chinhphu.vn/bo-van-hoa-the-thao-va-du-lich-cap-thu-hoi-cac-loai-giay-phep-trong-linh-vuc-bao-chi-phat-thanh-truyen-hinh-119250303101547827.htm'}]
 amendments=[{'document':'166/2025/NĐ-CP','effective_date':'2025-07-01','scope':'Điều 1 sửa nhiệm vụ mua sắm tập trung, chứng khoán, cấp huyện thành cấp xã và cơ cấu Bộ Tài chính','url':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/7/45314/57221-1-863-864.pdf#page=48','status':'partial_read'}, {'document':'109/2025/NĐ-CP','effective_date':'2025-06-01','scope':'điều chỉnh thanh tra, bãi bỏ một số quy định thanh tra tại các nghị định bộ, trong đó NĐ 33 và 35','url':'https://vbpl.moj.gov.vn/binhduong/Pages/vbpq-toanvan.aspx?ItemID=177754','status':'partial_read'}, {'document':'193/2025/NĐ-CP','effective_date':'2025-07-02','scope':'địa chất khoáng sản; bãi bỏ điểm b khoản 12 Điều 2 NĐ 33','url':'https://vbpl.moj.gov.vn/bonongnghiep/Pages/vbpq-toanvan.aspx?ItemID=179751','status':'indexed_excerpt_only'}]
 for name,items in [('fact_assessments.jsonl',assessments),('transfer_review.jsonl',reviews),('agency_coverage.jsonl',coverage),('document_review.jsonl',docs),('amendments_review.jsonl',amendments)]:write(out/name,items)
 summary={'facts_raw':len(assessments),'source_partial':sum(a['source_status']=='source_partially_verified' for a in assessments),'source_verified':0,'identity_pending':len(assessments),'unsupported':0,'new_facts':0,'retained_safe_dedup_from_04b':len(read(prev/'new_dedup.jsonl')),'both_qid_verified':0,'fact_effective_date_verified':0,'wikidata_t1_verified':0,'provisional':len(assessments),'corrupt_quotes':sum(a['original_quote_corrupted'] for a in assessments),'t2_agencies':len(coverage),'agency_partially_reviewed':sum(a['review_status']=='partial' for a in coverage),'agency_not_researched':sum(a['review_status']=='not_researched' for a in coverage),'agency_complete':0,'transfer_review':len(reviews),'transfer_explicit_report':sum(a['evidence_status']=='explicit_organizational_report' for a in reviews),'relation_pending':len(reviews),'updated_provisional':0,'updated_verified':0,'input_sha256':hashes,'limitation':'No claim of complete coverage or comprehensive legal reading.'}
 (out/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');assert all(sha(R/k)==v for k,v in hashes.items());print(json.dumps(summary,ensure_ascii=True))



def audit_04d():
 import csv,re
 previous=B/'runs/prompt04b_20261208'; audited=B/'runs/prompt04c_20261209'; out=B/'runs/prompt04d_20261209'
 source_pdf=out/'6378_TCBC_BTP_2025.pdf'
 inputs=[previous/'new_candidates_cumulative.jsonl',previous/'new_dedup.jsonl',previous/'manifest.json',audited/'fact_assessments.jsonl',audited/'agency_coverage.jsonl',audited/'transfer_review.jsonl',audited/'manifest.json',B/'runs/prompt04a_20261208/new_candidates.jsonl',B/'runs/prompt03a_20261208/temp_registry.json',source_pdf,R/'MINTQA-VI - tuần 5.pdf']
 qid_file=previous/'qid_candidate_review.jsonl'; inputs.append(qid_file)
 hashes={str(p.relative_to(R)):sha(p) for p in inputs}; assert source_pdf.exists() and not (out/'manifest.json').exists()
 facts=read(inputs[0]); assessments={x['fact_id']:x for x in read(inputs[3])}; assert len(facts)==len(assessments)==10
 expected={f'S3-04B-{i:02}-{j:02}' for i in [1,2,4,5] for j in [1,2]}
 assert {f['fact_id'] for f in facts if f['fact_id'].startswith('S3-04B')}==expected
 repaired=[]; review=[]
 for f in facts:
  old=f.get('quote'); new=dict(f); fid=f['fact_id']; a=assessments[fid]
  if fid in expected:
   group=int(fid.split('-')[2]); new['quote']=validate_recovered_quote(RECOVERED_QUOTES[group]); status='quote_verified'; page='62' if group in (1,2) else '63'; url=S; location=f'Thông cáo 6378/TCBC-BTP, chú thích 12, trang in {page}, PDF trang {page}'
   new['provenance']=list(new['provenance'])+[{'url':S,'source_kind':'Bộ Tư pháp thông cáo dẫn Kết luận 121','location':location,'source_type':'official_notice_secondary_to_121','quote':new['quote'],'quote_verified_against':'ảnh PDF ký số','retrieved':'2026-12-09'}]
  else:
   status='quote_not_affected';page=None;url=f['doc_url'];location='Báo Chính phủ, mục Hợp nhất 2 Bộ; thành lập Bộ Nông nghiệp và Môi trường'
  assert (new['fact_id'],new['subject'],new['relation'],new['object'])==(fid,f['subject'],f['relation'],f['object'])
  repaired.append(new); review.append({'fact_id':fid,'initial_quote_status':'corrupted' if fid in expected else 'not_affected','quote_status':status,'quote':new['quote'],'source_url':url,'page':page,'location':location,'source_status':a['source_status'],'new_status':'new_provisional','original_run':'prompt04b_20261208','source_note':'Quote xác minh nội dung nguồn; chưa xác minh văn bản pháp lý thực hiện, định danh, ngày fact hoặc Wikidata T1.'})
 candidates=[]; files=0; checked=0; parse_errors=[]
 # Scan target data records only, not URLs or ordinary question punctuation.
 for p in sorted(B.rglob('*')):
  if not p.is_file() or p.suffix.lower() not in ('.jsonl','.csv'):continue
  rel=p.relative_to(B).as_posix(); name=rel.lower()
  if not any(k in name for k in ('source1','source2','prompt02','prompt03')):continue
  files+=1
  try:
   with p.open('r',encoding='utf-8-sig',newline='') as fh:
    data=csv.DictReader(fh) if p.suffix.lower()=='.csv' else (json.loads(line) for line in fh if line.strip())
    for rownum,row in enumerate(data,2):
     value=row.get('quote') if isinstance(row,dict) else None
     if not isinstance(value,str) or not value:continue
     checked+=1
     if '\ufffd' in value or re.search(r'\w\?\w|\?{2,}',value):
      candidates.append({'file':rel,'row':rownum,'id':str(row.get('fact_id') or row.get('id') or row.get('clause_id') or ''),'quote':value,'status':'suspected_needs_manual_review'})
  except (UnicodeError,json.JSONDecodeError,csv.Error) as e:parse_errors.append({'file':rel,'error':type(e).__name__})
 scripts=[]
 for p in sorted((R/'scripts').glob('week5_*.py')):
  for lineno,line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
   if re.search(r'\w\?\w|\?{2,}',line) and not ('https://' in line or 'http://' in line): scripts.append({'file':str(p.relative_to(R)),'line':lineno,'status':'suspected_requires_review'})
 qid_rows=read(qid_file); qid_labels={'Q135267696':'Bộ Nông nghiệp và Môi trường sau 2025','Q10743687':'Bộ Xây dựng; phân biệt trước/sau 2025'}
 for q in qid_rows:
  assert q['qid_candidate'] in qid_labels and '?' in q['role']
  q['role']=qid_labels[q['qid_candidate']]
 write(out/'qid_candidate_review_corrected.jsonl',qid_rows)
 write(out/'facts_corrected.jsonl',repaired);write(out/'quote_review.jsonl',review);write(out/'other_quote_suspects.jsonl',candidates);write(out/'script_suspects.jsonl',scripts)
 counts={'fact_count':len(repaired),'quote_restored':sum(x['quote_status']=='quote_verified' for x in review),'quote_unresolved':sum(x['quote_status']=='quote_unresolved' for x in review),'quote_not_affected':sum(x['quote_status']=='quote_not_affected' for x in review),'source_partially_verified':sum(x['source_status']=='source_partially_verified' for x in review),'new_provisional':sum(x['new_status']=='new_provisional' for x in review),'qids_missing':sum(not x.get('subject_qid') or not x.get('object_qid') for x in repaired),'wikidata_t1_unverified':len(repaired),'agencies_incomplete':sum(x['review_status']!='complete' for x in read(inputs[4])),'transfer_relation_pending':sum(x['updated_status']=='relation_pending' for x in read(inputs[5])),'other_scan_files':files,'other_quote_fields_checked':checked,'other_quote_suspects':len(candidates),'other_parse_errors':parse_errors,'script_line_suspects':len(scripts),'source3_other_corrupt_role_labels':len(qid_rows),'input_sha256':hashes,'source_document_sha256':sha(source_pdf),'recovery':'PDF pages 62–63 visually checked; U+003F present in old literals and JSON; irrecoverable from damaged strings','scope':'suspect detection is heuristic; no claim of comprehensive verification'}
 (out/'manifest.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2)+'\n',encoding='utf8');assert all(sha(R/k)==v for k,v in hashes.items());print(json.dumps(counts,ensure_ascii=True))

if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]=='--audit-04c':audit_04c()
 elif len(sys.argv)==2 and sys.argv[1]=='--audit-04d':audit_04d()
 elif len(sys.argv)==1:main()
 else:raise SystemExit('usage: week5_source3_04b.py [--audit-04c|--audit-04d]')
