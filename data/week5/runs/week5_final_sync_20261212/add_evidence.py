import pathlib,json,hashlib,datetime,os
P=pathlib.Path('data/week5/runs/week5_final_sync_20261212');B=pathlib.Path('data/week5/runs/evidence_resolution_20261212')
def readl(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def write(n,rows):
 tmp=P/(n+'.tmp')
 with tmp.open('w',encoding='utf8') as f:
  for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  f.flush();os.fsync(f.fileno())
 os.replace(tmp,P/n)
cache=pathlib.Path('data/week5/recovery_20261211/wikidata_t1_responses.json');data=json.loads(cache.read_text(encoding='utf8'));v=next(x for x in data if x['qid']=='Q128426003');rev=v['response']['query']['pages'][0]['revisions'][0];claims=json.loads(rev['slots']['main']['content'])['claims']
assert rev['revid']==2281058729 and 'P585' not in claims
dates={'fact_id':'S7-09B-F1-JPN2025-DATE','revision_id':rev['revid'],'revision_timestamp':rev['timestamp'],'revision_url':'https://www.wikidata.org/w/index.php?oldid=2281058729','cache_sha256':hashlib.sha256(cache.read_bytes()).hexdigest(),'claims':{k:claims.get(k,[]) for k in ('P580','P582','P585')},'pre_t1_official_schedule':{'url':'https://www.formula1.com/en/latest/article/the-key-differences-and-stand-outs-from-the-2025-f1-calendar.1Et7BrKQ2N5X7t3k7OiRvd','published':'2024-04-12','observation':'F1 công bố Japan / Suzuka cho cuối tuần 04–06/04/2025'},'before_race_timetable':{'url':'https://www.formula1.com/en/latest/article/need-to-know-the-most-important-facts-stats-and-trivia-ahead-of-the-2025-japanese-grand-prix.7wkwX3bL2CsGjUvTgHP8JN.7wkwX3bL2CsGjUvTgHP8JN','published':'2025-04-03','observation':'F1 tách luyện tập 04/04, phân hạng 05/04, cuộc đua 06/04'},'conclusion':'P580/P582 mô tả ngày đầu/cuối cuối tuần; P585 vắng. Chưa chứng minh P582 tương đương hoặc không tương đương statement ngày đua thực tế theo đặc tả đánh giá; không tự gán PASS/FAIL.','C2':'UNKNOWN','new_revision_checked':False}
(P/'f1_date_review.json').write_text(json.dumps(dates,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
extra={
'S2-03A-UPD-CAOBANG-CHUTICH':{'source':'https://quochoi.vn/pages/tim-kiem.aspx?ItemID=97758','observation':'Nguồn Quốc hội được chỉ mục mô tả Lê Hải Hòa là Chủ tịch UBND tỉnh ngày 31/12/2025; trang mở trực tiếp không trả nội dung nên cần thêm văn bản gốc.','limitation':'Chưa đủ để chuyển verdict.'},
'S5-06A-UPD-QUANGNINH-BITHU':{'source':'https://xaydungchinhsach.chinhphu.vn/tieu-su-dong-chi-quan-minh-cuong-tan-bi-thu-tinh-uy-quang-ninh-119251203101616584.htm','observation':'Tiểu sử Chính phủ xác nhận số và ngày ký QĐ 2568; không xác nhận ngày hiệu lực từ bản gốc.','limitation':'Giữ C3 UNKNOWN.'},
's4-05b-foreign-001':{'source':'https://baochinhphu.vn/thu-tuong-pham-minh-chinh-trao-quyet-dinh-giao-quyen-bo-truong-bo-ngoai-giao-102250830110810056.htm','observation':'QĐ 1868/QĐ-TTg ngày 29/08/2025 giao quyền Bộ trưởng cho Lê Hoài Trung; Bùi Thanh Sơn tạm thôi giữ chức đến khi Quốc hội miễn nhiệm.','limitation':'Không coi quyền Bộ trưởng là Bộ trưởng chính thức; cần quyết định bổ nhiệm và hiệu lực.'}}
u=readl(P/'updated_fact_verification.jsonl')
for x in u:
 if x['fact_id'] in extra:x['final_sync_additional_observation']=extra[x['fact_id']]
write('updated_fact_verification.jsonl',u)
sample=readl(P/'sample_reviews_updated.jsonl')
for r in sample:
 if r['fact_id']==dates['fact_id']:r['new_f1_date_evidence_file']=str(P/'f1_date_review.json')
write('sample_reviews_updated.jsonl',sample)
print(json.dumps({'f1_date':'UNKNOWN','additional_updated':len(extra),'new_revisions':0},ensure_ascii=False))
