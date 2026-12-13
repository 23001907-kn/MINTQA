"""Prompt 04A: explicitly evidenced partial source-3 inventory; no old output mutation."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.week5_pipeline import Fact,deduplicate
R=Path(__file__).resolve().parents[1]; B=R/'data/week5'; O=B/'runs/prompt04a_20261208'
P=[B/'source3/176_2025_QH15.txt',B/'source3/README.md',R/'MINTQA-VI - tuần 5.pdf',R/'DINH_HUONG_MINTQA_VI.md',R/'src/week5_pipeline.py']
U08='https://congbao.chinhphu.vn/tai-ve-van-ban-so-08-2021-qh15-34157-36545'; U176='https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-176-2025-qh15-ve-co-cau-to-chuc-cua-chinh-phu-nhiem-ky-quoc-hoi-khoa-xv-119250219181918532.htm'; U35='https://vanban.chinhphu.vn/?classid=1&docid=212980&pageid=27160'; U25='https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-so-25-2025-nd-cp-quy-dinh-chuc-nang-nhiem-vu-quyen-han-cua-bo-noi-vu-119250226110813682.htm'; U41='https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-41-2025-nd-cp-44447.htm'; MERGE='https://xaydungchinhsach.chinhphu.vn/trien-khai-de-an-thanh-lap-bo-nong-nghiep-va-moi-truong-119250220121252904.htm'
old=['Bộ Quốc phòng','Bộ Công an','Bộ Ngoại giao','Bộ Nội vụ','Bộ Tư pháp','Bộ Kế hoạch và Đầu tư','Bộ Tài chính','Bộ Công Thương','Bộ Nông nghiệp và Phát triển nông thôn','Bộ Giao thông vận tải','Bộ Xây dựng','Bộ Tài nguyên và Môi trường','Bộ Thông tin và Truyền thông','Bộ Lao động - Thương binh và Xã hội','Bộ Văn hóa, Thể thao và Du lịch','Bộ Khoa học và Công nghệ','Bộ Giáo dục và Đào tạo','Bộ Y tế','Ủy ban Dân tộc','Ngân hàng Nhà nước Việt Nam','Thanh tra Chính phủ','Văn phòng Chính phủ']
new=['Bộ Quốc phòng','Bộ Công an','Bộ Ngoại giao','Bộ Nội vụ','Bộ Tư pháp','Bộ Tài chính','Bộ Công Thương','Bộ Nông nghiệp và Môi trường','Bộ Xây dựng','Bộ Văn hóa, Thể thao và Du lịch','Bộ Khoa học và Công nghệ','Bộ Giáo dục và Đào tạo','Bộ Y tế','Bộ Dân tộc và Tôn giáo','Ngân hàng Nhà nước Việt Nam','Thanh tra Chính phủ','Văn phòng Chính phủ']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build():
 assert len(old)==22 and len(new)==17
 rows=[]
 for moment,names in [('T1',old),('T2',new)]:
  for i,n in enumerate(names):
   group='bộ' if i<(18 if moment=='T1' else 14) else 'cơ quan ngang bộ'
   rows.append({'name':n,'moment':moment,'type':group,'research_id':None,'qid':None,'identity_status':'unresolved','name_present_other_moment':n in (new if moment=='T1' else old),'event_status':'specific_predecessor_successor_and_functions_need_review','source_url':U08 if moment=='T1' else U176,'source_clause':'Điều 1','relevant_effective_date':None if moment=='T1' else '2025-02-18','operation_date':None if moment=='T1' else '2025-03-01'})
 return rows

def main():
 hashes={str(p.relative_to(R)):sha(p) for p in P}; rows=build(); O.mkdir(parents=True,exist_ok=False)
 quote='Bộ Nông nghiệp và Môi trường được thành lập trên cơ sở hợp nhất Bộ Tài nguyên và Môi trường, Bộ Nông nghiệp và Phát triển nông thôn.'
 facts=[]
 for i,obj in enumerate(['Bộ Tài nguyên và Môi trường','Bộ Nông nghiệp và Phát triển nông thôn'],1):
  f=Fact(fact_id=f'S3-04A-NNMT-{i:02}',source_id='3',domain='tổ chức',label='New',subject='Bộ Nông nghiệp và Môi trường',subject_qid=None,relation='hình thành từ',object=obj,object_qid=None,old_value=None,intermediate_values=[],effective_date=None,passed_date=None,doc_url=MERGE,quote=quote,access_date='2026-12-08',label_source='news',in_sample=None,check_result='not_checked',fail_reason=None,label_status='provisional',object_type='entity',original_row_id=f'S3-04A-NNMT-{i:02}',input_file='official_online_evidence',input_row=i+1,provenance=[{'url':MERGE,'type':'government_news','quote':quote},{'url':U176,'type':'resolution','clause':'Điều 1, Điều 2','passed_date':'2025-02-18','document_effective_date':'2025-02-18','operation_date':'2025-03-01'},{'url':U35,'type':'decree_record','document_effective_date':'2025-03-01'}],review_reasons=['official_merger_instrument_and_clause_pending','research_entity_ids_and_qids_unverified','wikidata_statement_t1_not_checked','fact_effective_date_not_proven','cross_source_dedup_pending'])
  facts.append(f)
 unique,stats=deduplicate(facts)
 changes=[{'subject':'Bộ Nội vụ','relation':'quản lý nhà nước về lao động, tiền lương và bảo hiểm xã hội','source_url':U25,'source_clause':'Điều 2 khoản 11','status':'relation_pending','reason':'Quan hệ nhiều chức năng; chưa đối chiếu đầy đủ giá trị T1 và cùng chủ thể.'},{'subject':'Bộ Dân tộc và Tôn giáo','relation':'quản lý nhà nước về tín ngưỡng, tôn giáo','source_url':U41,'status':'relation_pending','reason':'Đơn vị mới; tiếp nhận chức năng không chứng minh hợp nhất toàn bộ bộ tiền nhiệm.'}]
 for name,items in [('agency_inventory.jsonl',rows),('new_candidates.jsonl',[x.model_dump(mode='json') for x in facts]),('new_dedup.jsonl',[x.model_dump(mode='json') for x in unique]),('organization_review.jsonl',changes)]:
  (O/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in items),encoding='utf8')
 summary={'t1':len(old),'t2':len(new),'event_count_documented_partial':1,'new_raw':len(facts),'new_safe_dedup':len(unique),'new_two_qid_verified':0,'new_date_exact_verified':0,'new_temporal_verified':0,'new_provisional':len(facts),'new_missing_qid':len(facts),'new_missing_source':0,'updated_raw':0,'updated_verified':0,'updated_relation_pending_review_rows':len(changes),'coverage':'partial; noninventoried 2025 transfers and unchanged-name agency identity unresolved','dedup':stats,'input_sha256':hashes}
 (O/'manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');assert all(sha(R/p)==h for p,h in hashes.items());print(json.dumps(summary,ensure_ascii=True))
if __name__=='__main__':main()