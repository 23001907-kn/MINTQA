"""Export an unverified research pilot deterministically from Phase 05C."""
from __future__ import annotations
import argparse, csv, hashlib, io, json
from collections import Counter
from pathlib import Path
from src.qa_draft import QADraft

INPUT=Path('data/drafts/mintqa_vi_pilot_05c.jsonl')
FILES=('facts.csv','chains.jsonl','mintqa_vi.jsonl','report.md')
NEW_QUESTION='Nền văn hóa mà trống đồng Ngọc Lũ thuộc về tồn tại trong khoảng thời gian nào?'

def jd(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def jl(rows): return ''.join(jd(x)+'\n' for x in rows)

def build(pytest_result: str):
    raw=INPUT.read_bytes(); rows=[json.loads(x) for x in raw.decode('utf8').splitlines() if x.strip()]
    facts={}; chains={}; samples=[]; questions=set(); assessed=[]
    for row in rows:
        draft=QADraft.model_validate(row['draft']); quality=row['quality_status']
        assert row['review_status']=='DRAFT_UNVERIFIED' and row['gold_eligible'] is False and row['released'] is False
        assert draft.review_status=='DRAFT_UNVERIFIED' and draft.gold_eligible is False and draft.released is False
        assert quality in {'KEEP_DRAFT','REVISE','REJECT'}
        assessed.append({'id':draft.sample_id,'quality':quality,'question':draft.question})
        if quality!='KEEP_DRAFT': continue
        assert draft.hop_count==2 and len(draft.evidence_references)==2
        refs={e['fact_id']:e for e in draft.evidence_references}
        assert len(refs)==2 and set(refs)==set(draft.ordered_fact_ids)
        for i,fid in enumerate(draft.ordered_fact_ids):
            e=refs[fid]; snapshot=e['source_snapshot']; body=Path(snapshot['saved_path']).read_bytes()
            assert hashlib.sha256(body).hexdigest()==snapshot['sha256'] and e['evidence_passage'] in body.decode('utf8')
            assert e['relation_id']==draft.relation_path[i] and e['object_vi']==draft.intermediate_answers[i]
            if i: assert e['subject_vi']==draft.intermediate_answers[i-1]
            value=draft.entity_path[i+1]
            fact={'fact_id':fid,'subject_id':draft.entity_path[i],'subject_vi':e['subject_vi'],
                  'relation_id':e['relation_id'],'object_id':value if i<draft.hop_count-1 or draft.final_answer_id_or_literal['kind']=='entity' else None,
                  'object_vi':e['object_vi'],'source_url':e['source_url'],'evidence_id':e['evidence_id'],
                  'evidence_passage':e['evidence_passage'],'evidence_location':e['evidence_location'],
                  'source_snapshot':snapshot,'evidence_status':'SOURCE_PASSAGE_CANDIDATE_UNVERIFIED','human_verified':False}
            if fid in facts: assert facts[fid]==fact
            facts[fid]=fact
        chain={'chain_id':draft.chain_id,'hop_count':draft.hop_count,'fact_ids':draft.ordered_fact_ids,
               'entity_path':draft.entity_path,'relation_path':draft.relation_path,'answer_id_or_literal':draft.final_answer_id_or_literal,
               'validation_status':'STRUCTURE_CHECKED_UNVERIFIED','temporal_status':draft.temporal_status}
        assert chain['chain_id'] not in chains;chains[chain['chain_id']]=chain
        question=NEW_QUESTION if draft.relation_path==['SOURCE_CULTURE','SOURCE_CULTURE_PERIOD'] else draft.question
        assert question.casefold() not in questions;questions.add(question.casefold())
        domain='văn hóa và di sản' if draft.relation_path==['SOURCE_CULTURE','SOURCE_CULTURE_PERIOD'] else 'văn học'
        samples.append({'id':draft.sample_id,'question':question,'answer':draft.answer,'subquestions':draft.subquestions,
                        'intermediate_answers':draft.intermediate_answers,'hop_count':draft.hop_count,
                        'fact_ids':draft.ordered_fact_ids,'chain_id':draft.chain_id,
                        'evidence_references':draft.evidence_references,'quality_status':quality,
                        'review_status':'DRAFT_UNVERIFIED','gold_eligible':False,'released':False,
                        'domain':domain,'answer_id_or_literal':draft.final_answer_id_or_literal,
                        'temporal_status':draft.temporal_status,'answer_ambiguity_status':draft.answer_ambiguity_status,
                        'warning_reasons':draft.warning_reasons,'retrieval_multihop':row.get('retrieval_multihop'),
                        'shortcut_assessment':row.get('shortcut_assessment'),'same_passage_contains_both':row.get('same_passage_contains_both')})
    assert len(assessed)==6 and Counter(x['quality'] for x in assessed)=={'KEEP_DRAFT':5,'REVISE':1}
    assert len(samples)==5 and len(chains)==5
    for s in samples:
        c=chains[s['chain_id']]; assert c['fact_ids']==s['fact_ids'] and len(s['fact_ids'])==len(s['subquestions'])==len(s['intermediate_answers'])==s['hop_count']
        assert all(f in facts for f in s['fact_ids']) and s['intermediate_answers'][-1]==s['answer']
    assert set(facts)=={f for c in chains.values() for f in c['fact_ids']}
    columns=['fact_id','subject_id','subject_vi','relation_id','object_id','object_vi','source_url','evidence_id','evidence_passage','evidence_location','source_snapshot','evidence_status','human_verified']
    buf=io.StringIO(newline=''); writer=csv.DictWriter(buf,fieldnames=columns,lineterminator='\n');writer.writeheader()
    for fact in sorted(facts.values(),key=lambda x:x['fact_id']):
        row=dict(fact);row['source_snapshot']=jd(row['source_snapshot']);row['human_verified']='false';row['object_id']=row['object_id'] or '';writer.writerow(row)
    inputhash=hashlib.sha256(raw).hexdigest(); pattern=Counter(s['domain'] for s in samples)
    table='\n'.join(f"| {i} | {s['question']} | {s['answer']} | [Hop 1]({s['evidence_references'][0]['source_url']}) · [Hop 2]({s['evidence_references'][1]['source_url']}) |" for i,s in enumerate(samples,1))
    report=f'''# Phase 06 — Pilot QA tiếng Việt chưa xác minh\n\n## Mục tiêu và phương pháp\n\nPilot khảo sát cách kết hợp hai quan hệ cho câu hỏi tiếng Việt trong văn học và di sản. Dữ liệu lấy từ `data/drafts/mintqa_vi_pilot_05c.jsonl` (SHA-256 `{inputhash}`), không mở rộng nguồn. Năm mẫu `KEEP_DRAFT` được đưa vào pilot; một mẫu Nguyễn Du–Huế vẫn `REVISE` và chỉ tồn tại trong draft 05C. Phân loại là đánh giá hỗ trợ nghiên cứu, không phải người review phê duyệt. Không mẫu nào là gold benchmark hoặc đã phát hành.\n\nMỗi fact trong CSV gồm chủ thể, quan hệ, đối tượng, ID và một đoạn evidence cùng URL, nguồn gốc, hash và thời điểm ghi nhận. `chains.jsonl` lưu thứ tự fact, quan hệ và đường đi. `mintqa_vi.jsonl` lưu câu hỏi, đáp án, câu hỏi con, fact/chain/evidence ID và cảnh báo. ID gốc được giữ nguyên; `source05b:`/`source05c:` là ID cục bộ, không phải QID. Literal được giữ nguyên theo nguồn.\n\nCác câu được xây dựng bằng template có kiểm tra ở 04B–05C; xuất lại từ 05C, không dùng LLM hay API. Câu Ngọc Lũ được diễn đạt lại: “{NEW_QUESTION}” Đáp án là khoảng tồn tại của **văn hóa Đông Sơn**, không phải niên đại chiếc trống.\n\n## Kết quả chất lượng\n\n- Tổng: **{len(samples)} QA, {len(facts)} fact, {len(chains)} chain**, tất cả 2 hop; lĩnh vực {dict(pattern)}.\n- 5/5 QA giữ `KEEP_DRAFT`, `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`; không có REVISE/REJECT trong file QA. Tất cả evidence là ứng viên chưa được người thật xác minh.\n- **{len(facts)} fact có đoạn và URL nguồn**, hash bản lưu văn bản hợp lệ; 0 nguồn được khẳng định đã được reviewer xác minh. Các đoạn của mỗi QA có thể nằm trong cùng trang hoặc nguồn khác; chưa có mẫu nào chứng minh cần truy xuất nhiều tài liệu.\n- Không có câu hỏi trùng chính xác trong 5 mẫu; nhiều mẫu cùng cấu trúc tác phẩm–tác giả nên vẫn có sự tương đồng. Cả 5 có nguy cơ shortcut hoặc nguồn đơn lẻ chứa cả hai quan hệ; tính duy nhất chưa chứng minh trên tập nguồn đầy đủ.\n- Không tìm thấy mâu thuẫn trực tiếp trong các đoạn đã kiểm tra; không chứng minh không có mâu thuẫn bên ngoài. Địa danh huyện Điện Bàn theo cách nguồn mô tả, không suy ra địa giới hiện tại. Quy chiếu tác phẩm/nhân vật và đơn vị thời gian cần review.\n\n| # | Câu hỏi | Đáp án ứng viên | Nguồn theo hop |\n|---|---|---|---|\n{table}\n\n## Nguồn và giới hạn\n\nCác URL và vị trí đoạn nằm tại từng fact/evidence. Snapshot ở `data/raw/phase05c_rendered/` là văn bản công cụ web hiển thị, có thể rút gọn hoặc cache; hash là hash của bản hiển thị, không phải HTML gốc. Thời điểm là lúc ghi nhận văn bản, không phải ngày xuất bản hay lúc tải từ máy chủ nguồn. Các fact vẫn cần review; ba câu cùng dùng quan hệ tác phẩm–tác giả, một số nguồn có cùng cơ quan. 5 mẫu là pilot nội bộ, chưa phù hợp làm benchmark gold. Trước khi mở rộng cần lưu nguồn gốc khi được phép, kiểm tra nguồn độc lập, tính duy nhất, shortcut và xác nhận con người.\n\n## Kiểm thử\n\n` .\\.venv\\Scripts\\python.exe -m pytest -q `: {pytest_result}. Đã kiểm tra đọc CSV/JSONL UTF-8, khóa ngoại, trạng thái chưa gold và tái lập byte của các file đầu ra từ cùng đầu vào và tham số.\n'''
    return {'facts.csv':buf.getvalue(),'chains.jsonl':jl(sorted(chains.values(),key=lambda x:x['chain_id'])),'mintqa_vi.jsonl':jl(samples),'report.md':report}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',default='data/pilot');parser.add_argument('--pytest-result',required=True);args=parser.parse_args()
    outputs=build(args.pytest_result);target=Path(args.output_dir);target.mkdir(parents=True,exist_ok=True)
    if any((target/name).exists() for name in FILES): raise FileExistsError('Refusing to overwrite pilot outputs')
    for name,text in outputs.items():
        with (target/name).open('x',encoding='utf8',newline='') as f:f.write(text)
    print(f'Exported {len(outputs)} files to {target}')
if __name__=='__main__':main()