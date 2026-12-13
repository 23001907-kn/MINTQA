import json, pathlib, csv, collections, hashlib, datetime
from src.week5_pipeline import REQUIRED, Fact
p=pathlib.Path('data/week5/runs/prompt09b_20261209')
read=lambda x:[json.loads(s) for s in (p/x).read_text(encoding='utf8').splitlines()]
selected=read('selected_locked.jsonl'); screening=read('screening.jsonl')
info=[
('2024–2025','https://www.tennis.kiwi/assets/Tennis-New-Zealand-2025-Annual-Report-online.pdf','giải diễn ra từ cuối 2024 đến đầu 2025; chưa xác định ngày bắt đầu phù hợp','unresolved'),
('1985','https://openjicareport.jica.go.jp/pdf/12023446_02.pdf','cầu đã tồn tại trước T1','not_new'),
('1989','https://www.vietnam.ttu.edu/general/','trung tâm liên quan đã tồn tại trước T1; cần đối chiếu tổ chức lưu trữ hợp nhất','unresolved'),
('2024–2025','https://www.wtatennis.com/tournaments/1049/auckland/2025/scores/LS001','trận chung kết 2025 không tự là ngày bắt đầu giải','unresolved'),
('2016','https://metro.bemplc.co.th/Line-Maps?Line=2&Station=50&lang=en','ga trên tuyến khai thác trước T1; cần chứng cứ riêng ngày mở ga','unresolved'),
('trước 2025','https://www.hrnk.org/wp-content/uploads/2022/08/HRNK-and-Collins-2019-Organization-and-Guidance-Department.pdf','cơ quan an ninh quân đội được nhắc trước T1; đồng nhất tên cần xác minh','unresolved'),
('2024–2025','https://www.wtatennis.com/tournaments/1049/auckland/2025/scores/LD001','chung kết năm 2025 không chứng minh ngày bắt đầu nội dung đôi','unresolved'),
('trước 2025','https://dantri.com.vn/thoi-su/ham-chui-o-cua-ngo-phia-dong-tphcm-dang-do-sau-8-nam-thi-cong-20241203152555752.htm','nút giao đã có trước T1; hầm chui là hạng mục riêng','unresolved'),
('trước 2025','https://researchcentre.army.gov.au/sites/default/files/spotlight_brief_2-22_operational_overview_of_the_russian_invasion.pdf','tập đoàn quân được nhắc năm 2022; danh xưng cần đối chiếu','unresolved'),
('2025','https://www.jma.go.jp/jma/press/2603/27a/2025kakutei.pdf','bão trong mùa có ngày cụ thể nhưng không đồng nhất với ngày bắt đầu cả mùa','unresolved'),
('2019','https://btsgif.listedcompany.com/misc/ar/20200707-btsgif-ar2019_2020-en.pdf','ga đã mở trước T1','not_new'),
('1980','https://vufo.org.vn/Lien-hiep-cac-to-chuc-huu-nghi-Viet-Nam-mo-rong-hop-tac-vi-hoa-binh-08-104509.html?lang=vn','Đại học Hòa bình Liên Hợp Quốc, Costa Rica, thành lập trước T1','not_new'),
('2025','https://www.formula1.com/en/latest/article/verstappen-surges-to-fourth-consecutive-japanese-gp-victory-ahead-of-norris.1MOpqos1ljTyhFILJKiHZD','cuộc đua 06/04/2025 tại Suzuka; T1 KG chưa kiểm tra','new_provisional'),
('2018','https://btsapp1.bts.co.th/website/eng/info/info-history.html','ga đã mở trước T1','not_new'),
('2025–2026','https://www.efl.com/news/2025/july/04/carabao-cup-preliminary-round-and-round-one-schedule-confirmed/','lịch vòng sơ bộ 2025; thiếu nội dung Wikipedia trong cache, chưa xác minh đồng nhất','unresolved')]
research=[]
for row,(year,url,note,status) in zip(selected,info):
 research.append({'selection_index':row['selection_index'],'pageid':row['pageid'],'logid':row['logid'],'title':row['title_at_log'],'qid_candidate':row['current_qid_candidate'],'year':year,'independent_url':url,'independent_source_checked':True,'source_publication_date':None,'relation':'ngày thành lập/diễn ra hoặc địa điểm','finding':note,'conclusion':status,'wikipedia_cached_intro_read':row['has_current_extract'],'quote':None,'t1_wikidata_status':'unverified','notes':'Ngày công bố và trích dẫn chưa trích xuất có cấu trúc; không suy diễn.'})
with (p/'research.jsonl').open('x',encoding='utf8') as f:
 for x in research:f.write(json.dumps(x,ensure_ascii=False)+'\n')
selids={x['logid']:x for x in selected}
for x in screening:
 if x['logid'] in selids and x['has_current_extract']:
  x['content_reviewed']=True;x['content_scope']='cached intro only';x['evidence_level']='cached_intro_reviewed_09B'
with (p/'screening_enriched.jsonl').open('x',encoding='utf8') as f:
 for x in screening:f.write(json.dumps(x,ensure_ascii=False)+'\n')
common={'source_id':'7','domain':'thể thao','label':'New','subject':'Giải đua ô tô Công thức 1 Nhật Bản 2025','subject_qid':'Q128426003','old_value':None,'effective_date':'2025-04-06','passed_date':None,'intermediate_values':[],'access_date':'2026-12-09','label_source':'official_doc','in_sample':False,'check_result':'not_checked','fail_reason':None}
facts=[]
for fid,rel,obj,qid,url,quote,otype in [
('S7-09B-F1-JPN2025-DATE','ngày diễn ra cuộc đua','2025-04-06',None,info[12][1],'Apr 06, 2025','date'),
('S7-09B-F1-JPN2025-VENUE','địa điểm tổ chức cuộc đua','Suzuka Circuit','Q174170',info[12][1],'at the Suzuka Circuit','entity')]:
 d={**common,'fact_id':fid,'relation':rel,'object':obj,'object_qid':qid,'doc_url':url,'quote':quote}
 d={k:d[k] for k in REQUIRED}; facts.append(d)
 Fact(**d,object_type=otype,original_row_id=fid,input_file='research.jsonl',input_row=14,provenance=[{'source_id':'7','url':url}],event_date='2025-04-06',event_evidence=url,t1_statement_status='unknown',label_status='provisional',subject_identity_status='verified',object_identity_status='verified')
with (p/'facts.jsonl').open('x',encoding='utf8') as f:
 for x in facts:f.write(json.dumps(x,ensure_ascii=False)+'\n')
with (p/'fact_status.jsonl').open('x',encoding='utf8') as f:
 for x in facts:f.write(json.dumps({'fact_id':x['fact_id'],'source_verified':True,'temporal_verified':True,'temporal_scope':'event date in 2025, not historical KG absence','identity_verified':True,'wikidata_verified':False,'benchmark_verified':False,'t1_statement_status':'unknown','label_status':'provisional','cross_source_dedup':'unverified across all source 1–6'},ensure_ascii=False)+'\n')
stats={'logs':len(screening),'unique_pageids':len({x['pageid'] for x in screening if x['pageid']>0}),'missing_pageid_zero_logs':sum(x['pageid']==0 for x in screening),'groups':dict(collections.Counter(x['preliminary_group'] for x in screening)),'title_screened':sum(x['title_screened'] for x in screening),'content_reviewed':sum(x['content_reviewed'] for x in screening),'content_review_note':'09A 21; 09B additional cached intro only 14, not necessarily full articles','candidates_new':len(research),'candidates_total_including_09a':5+len(research),'independent_sources_09b':sum(x['independent_source_checked'] for x in research),'raw_facts':len(facts),'unique_facts_internal':len({(x['subject_qid'],x['relation'],x['object_qid'] or x['object']) for x in facts}),'new_provisional':len(facts),'new_verified':0,'kg_new':0,'unresolved_09b':sum(x['conclusion']=='unresolved' for x in research),'fact_subject_qid_verified':len(facts),'facts_both_entity_qids_verified':sum(bool(x['subject_qid'] and x['object_qid']) for x in facts),'exact_event_date':len(facts),'cross_source_duplicates':'unknown','http_429_09a':22,'http_429_09b':0,'new_viwiki_api_requests_09b':0,'wikidata_historical_attempts_09b':1,'wikidata_historical_result':'web tool internal error; no inference of absence','wall_time_seconds':'not measured reliably','scope':'800 retained logs; quarterly continuation not scanned'}
(p/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
