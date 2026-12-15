import json,pathlib
P=pathlib.Path('data/week5/final_three_tasks_20261211')
items=[
 {'id':'SOURCE_COMPLETENESS','tasks':[1,2],'reason':'Nguon 1–5 chua kiem ke day du, danh tinh cu/moi va thoi diem cua nhieu quan he chua duoc xac minh.','evidence':'source_coverage.json'},
 {'id':'CROSS_SOURCE_DEDUP','tasks':[1,2],'reason':'Khử trùng ngữ nghĩa xuyên nguồn chưa hoàn tất; hai ID nguồn 2/5 đã gộp attribution.','evidence':'dedup_audit.json'},
 {'id':'UNRESOLVED_SAMPLE','tasks':[2],'reason':'76 lượt chưa đủ evidence cho các điều kiện; Wilson và yield chính thức của các nguồn đó là NA.','evidence':'sample_reviews.jsonl'},
 {'id':'F1_SEMANTIC_TIME','tasks':[1,2],'reason':'Revision T1 đã chứa P580/P582 mô tả lịch sự kiện; chưa kết luận tương đương với ngày đua thực tế.','evidence':'f1_t1_semantic_review.json'},
 {'id':'T1_CORPUS','tasks':[3],'reason':'Chưa tìm được snapshot gần T1 đủ coverage và kiểm toàn vẹn; bốn mirror 404 không chứng minh mọi archive đều thiếu.','evidence':'mirror_probes.json'},
 {'id':'BOT_HISTORY','tasks':[3],'reason':'629 subject bot_stub unknown; cần revision tạo bài, quyền bot theo thời gian và văn bản T1.','evidence':'bot_summary.json'},
 {'id':'FR_MEDIAN','tasks':[3],'reason':'Chưa có fact_pop T1; quy tắc xử lý bằng median dương còn cần quyết định.','evidence':'relation_popularity.json'},
 {'id':'VI_UPD','tasks':[1,2,3],'reason':'VI-UPD chưa có fact Updated PASS hoặc câu chính thức; 20 draft ở priority pivot không tính benchmark.','evidence':'data/week5/runs/priority_pivot_20261211/vi_upd_gap_report.json'},
 {'id':'SECTION9','tasks':[3],'reason':'Bảy kiểm định mục 9 cần benchmark, kết quả mô hình và 300 câu do hai người chấm độc lập.','evidence':'data/week5/runs/priority_pivot_20261211/section9_checklist.json'}]
(P/'blockers.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf8')