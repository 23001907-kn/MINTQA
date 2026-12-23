import pathlib,json,copy,hashlib
W=pathlib.Path('data/week5'); D=W/'delivery_current'; O=W/'work/recovery_20261216'; p=D/'candidate_facts_20_fields.jsonl'
rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]; old=next(x for x in rows if x['fact_id']=='S1-1665-027-origin-1'); before=copy.deepcopy(old)
assert old['object']=='thị trấn Nghènxã Thiên Lộc (trước sắp xếp; cần định danh)'
assert not any(x['fact_id']=='S1-1665-027-origin-recovery16-01' for x in rows)
quote='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của thị trấn Nghèn xã Thiên Lộc và xã Vượng Lộc thành xã mới có tên gọi là xã Can Lộc.'
old['object']='thị trấn Nghèn (trước sắp xếp; cần định danh)'; old['quote']=quote; old['label_source']='official_doc'; old['fail_reason']={'1':'Tách lỗi ghép tên theo khoản 27; QID, điều kiện New, ngày và dedup ngữ nghĩa chưa xác minh.'}
new=copy.deepcopy(old); new['fact_id']='S1-1665-027-origin-recovery16-01'; new['object']='xã Thiên Lộc (trước sắp xếp; cần định danh)'; rows.append(new)
assert all(len(x)==20 for x in rows) and len({x['fact_id'] for x in rows})==len(rows)
signed=W/'runs/prompt02a_20261208/signed_resolutions/1665.pdf'; gaz=W/'work/source1_batch_stage_20261213_v2/congbao_803_804.pdf'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
e={'resolution':'1665/NQ-UBTVQH15','article':1,'clause':27,'classification':'PARSER_ERROR','finding':'Hai danh từ có loại hành chính riêng: thị trấn Nghèn và xã Thiên Lộc; bộ tách đã ghép thành một đối tượng. Bản ký số và Công báo in liền không có dấu phẩy; tách theo danh từ loại, không thêm dấu vào nguyên văn.','signed_pdf':str(signed),'signed_pdf_page':3,'signed_pdf_sha256':sha(signed),'gazette':str(gaz),'gazette_page':5,'gazette_sha256':sha(gaz),'before':before,'after':old,'added':new,'scope':'toàn bộ diện tích và dân số','verdict':'UNVERIFIED','caveat':'Cần xác minh QID, ngày hiệu lực fact, điều kiện New và dedup xuyên nguồn; không xác nhận nghị quyết hoàn chỉnh.'}
(O/'nq1665_clause27_correction.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('candidate',len(rows),'changed 1 added 1')
