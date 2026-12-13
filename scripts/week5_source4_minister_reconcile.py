"""Stage source-4 official evidence without asserting ministry continuity or final verdict."""
import json,pathlib,re,unicodedata,hashlib
from bs4 import BeautifulSoup
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2'); OLD=P/'government_members_2024.html'; NEW=P/'government_members_2025.html'
a=BeautifulSoup(OLD.read_text(encoding='utf8'),'html.parser'); b=BeautifulSoup(NEW.read_text(encoding='utf8'),'html.parser')
norm=lambda s:' '.join(unicodedata.normalize('NFC',s).casefold().split())
pars=[p.get_text(' ',strip=True) for p in a.select('div.detail-content p')]
items=[]
for d in b.select('div.item'):
 title=d.select_one('.job-title');names=d.select('.name')
 if not title or not names:continue
 title=title.get_text(' ',strip=True)
 if 'bộ trưởng' not in norm(title):continue
 items.append({'title':title,'members':[n.get_text(' ',strip=True) for n in names]})
config=[('noi-vu','Bộ Nội vụ','Phạm Thị Thanh Trà','Đỗ Thanh Bình','2025-10-25','https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm'),('xay-dung','Bộ Xây dựng','Nguyễn Thanh Nghị','Trần Hồng Minh','2025-02-18','https://xaydungchinhsach.chinhphu.vn/nghi-quyet-so-184-2025-qh15-phe-chuan-bo-nhiem-bo-truong-nhiem-ky-2021-2026-119250223111623155.htm'),('khcn','Bộ Khoa học và Công nghệ','Huỳnh Thành Đạt','Nguyễn Mạnh Hùng','2025-02-18','https://xaydungchinhsach.chinhphu.vn/nghi-quyet-so-184-2025-qh15-phe-chuan-bo-nhiem-bo-truong-nhiem-ky-2021-2026-119250223111623155.htm')]
old_url='https://xaydungchinhsach.chinhphu.vn/danh-sach-thanh-vien-chinh-phu-nhiem-ky-2021-2026-119240829163921063.htm';new_url='https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614'
base=[json.loads(s) for s in pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
out=[]
for slug,subject,old,new,date,url in config:
 p=next(x for x in pars if old in x and norm(subject) in norm(x))
 n=next(x for x in items if norm(subject) in norm(x['title']) and any(new in y for y in x['members']))
 dup=[x['fact_id'] for x in base if str(x.get('source_id'))=='4' and norm(x.get('subject',''))==norm(subject)]
 if dup:raise ValueError((subject,dup))
 out.append({'fact_id':f'S4-2025-{slug}-minister-review','source_id':'4','domain':'nhân sự','label':'Updated','subject':subject,'subject_qid':None,'relation':'bộ trưởng chính thức','object':new,'object_qid':None,'old_value':old,'intermediate_values':None,'effective_date':None,'passed_date':date,'doc_url':url,'quote':'; '.join(n['members']),'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'review':{'old_source_url':old_url,'old_source_quote':p,'new_source_url':new_url,'new_source_title':n['title'],'new_source_members':n['members'],'source_sha256':{q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in (OLD,NEW)},'ministry_continuity':'UNVERIFIED_AFTER_2025_REORGANIZATION','appointment_effective_date':'VERIFY_APPOINTMENT_DECISION_VERSUS_APPROVAL','endpoints_and_intermediate':'VERIFY','cross_source_dedup':'PENDING'}})
(P/'source4_minister_candidates_stage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
(P/'source4_government_roster_stage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in items),encoding='utf8')
print(json.dumps({'government_office_groups':len(items),'new_candidate_records':len(out),'verdict':'UNVERIFIED'},ensure_ascii=False))