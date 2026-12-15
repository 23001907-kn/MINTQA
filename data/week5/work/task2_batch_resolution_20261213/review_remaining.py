import json,pathlib
p=pathlib.Path('data/week5/work/task2_batch_resolution_20261213');f=p/'c5_grouped.jsonl';a=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()]
for x in a:
 e=x['conditions'].get('evidence') or {}
 if x['conditions'].get('review_status')=='PENDING_TEACHER_DECISION':reason='Câu hỏi tiền thân còn lại chờ cô phê duyệt; chưa chuyển điều kiện.'
 elif x['source_id']=='1':reason='Quan hệ có nhiều tiền thân; câu hỏi thuận chiều không đảm bảo một đáp án, chưa có câu khác chứng minh duy nhất và không lộ đáp án.'
 elif x['source_id']=='2':reason='Tỉnh mới cùng tên một tiền thân; câu hỏi loại trừ có thể lộ tên đáp án, cần thẩm định câu hỏi và định danh.'
 else:reason='Bộ hợp nhất có nhiều tiền thân hoặc trùng tên cũ/mới; chưa có câu thuận chiều duy nhất và không lộ đáp án.'
 x['batch_review']={'conclusion':'UNKNOWN','reason':reason,'new_question_verified':False}
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in a),encoding='utf8')
c1=[{'fact_id':'S3-04B-01-01','url':'https://xaydungchinhsach.chinhphu.vn/cong-bo-nghi-dinh-ve-chuc-nang-nhiem-vu-quyen-han-co-cau-to-chuc-cua-bo-tai-chinh-sau-hop-nhat-119250303191943458.htm'}, {'fact_id':'S3-04B-02-01','url':'https://xaydungchinhsach.chinhphu.vn/bo-nhiem-nhan-su-lanh-dao-cac-don-vi-thuoc-truc-thuoc-bo-xay-dung-119250304075451606.htm'}, {'fact_id':'S3-04B-04-01','url':'https://xaydungchinhsach.chinhphu.vn/phuong-an-sap-xep-bo-may-cac-bo-tong-cuc-tap-doan-tong-cong-ty-119250112182044853.htm'}, {'fact_id':'S3-04B-05-01','url':'https://xaydungchinhsach.chinhphu.vn/phuong-an-sap-xep-bo-may-cac-bo-tong-cuc-tap-doan-tong-cong-ty-119250112182044853.htm'}]
for x in c1:x.update(status='UNKNOWN',reason='Nguồn nêu hợp nhất/giữ tên; triple hiện dùng cùng tên cho bộ cũ và bộ sau sắp xếp. Chưa đủ chứng minh danh tính pháp lý subject/object và ngữ nghĩa hình thành từ; không suy C1 PASS.')
(p/'c1_source_checks.json').write_text(json.dumps(c1,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('C5 reviewed',len(a),'C1 checked',len(c1))
