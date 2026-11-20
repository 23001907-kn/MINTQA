"""Reproduce Phase 04B offline using preserved project inputs."""
import collections,csv,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from src.io_utils import read_csv
from src.schemas import KnowledgeFact
from src.qa_draft import assess

INPUTS=['data/processed/runs/20261119T100153-03bc7f32/facts.csv','data/candidates/chain_candidates_03b.jsonl','data/candidates/evidence_first_chains.jsonl','data/candidates/source_first_chains.jsonl','data/processed/evidence_index_03d.jsonl','data/review/contradiction_review.csv']
OUTPUTS=['data/drafts/mintqa_vi_pilot_04b.jsonl','data/processed/qa_generation_stats_04b.json','data/processed/qa_rejection_reasons_04b.json','docs/phase04b_rejection_analysis.md','docs/phase04b_pilot_report.md']

def readlines(p):
    with open(p,encoding='utf8') as f: return [json.loads(s) for s in f if s.strip()]
def jsontext(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def create(p,s):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:f.write(s)
def is_duplicate(draft, seen):
    return (draft.question.casefold(), draft.answer.casefold()) in seen

def main():
    if any(Path(p).exists() for p in OUTPUTS): raise FileExistsError('Phase 04B output exists; refusing overwrite')
    fs=read_csv(INPUTS[0],KnowledgeFact); facts={f.fact_id:f for f in fs}
    chains=[x for x in readlines(INPUTS[1]) if x['num_hops'] in (2,3)]
    ev={e['fact_id']:e for e in readlines(INPUTS[4])}
    with open(INPUTS[5],encoding='utf-8-sig',newline='') as f: conflicts={r['fact_id'] for r in csv.DictReader(f) if r['fact_id']}
    hashes={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in INPUTS}
    # Stable sorting and capped patterns reduce repetition; every rejected chain has one primary reason.
    results=[]; drafts=[]; seen=set(); by_pattern=collections.Counter()
    for c in sorted(chains,key=lambda x:x['chain_id']):
        reason,d=assess(c,facts,conflicts,ev)
        if d:
            key=(d.question.casefold(),d.answer.casefold()); pattern=tuple(d.relation_path)
            if is_duplicate(d,seen): reason='duplicate_question_answer'
            elif by_pattern[pattern]>=3: reason='excessive_redundancy_pattern_cap'
            elif len(drafts)>=20: reason='pilot_capacity'
            else:
                seen.add(key);by_pattern[pattern]+=1; drafts.append(d)
        results.append({'chain_id':c['chain_id'],'primary_reason':reason,'secondary_reasons':d.warning_reasons if d else [],'category':'B_DRAFT_UNVERIFIED' if not reason else 'A_NOT_SELECTED'})
    original_ids={x['chain_id'] for x in chains}
    for c in readlines(INPUTS[3]):
        if c['chain_id'] not in original_ids:
            results.append({'chain_id':c['chain_id'],'primary_reason':'known_contradiction' if c.get('contradiction_warning') else 'unsupported_source_native_format','secondary_reasons':[c.get('contradiction_warning','')] if c.get('contradiction_warning') else [],'category':'A_NOT_SELECTED'})
    counts=collections.Counter(x['primary_reason'] for x in results if x['primary_reason'])
    data=''.join(json.dumps(d.model_dump(mode='json'),ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for d in drafts)
    stats={'chains_analyzed':len(results),'drafts':len(drafts),'hop_counts':dict(collections.Counter(str(d.hop_count) for d in drafts)),'relation_patterns':{' -> '.join(k):v for k,v in by_pattern.items()},'reviewable_later':0,'evidence_complete_verified':0,'insufficient_evidence':sum('INSUFFICIENT_OR_AMBIGUOUS_EVIDENCE' in d.warning_reasons for d in drafts),'multiple_observed_answers':sum(d.answer_ambiguity_status=='MULTIPLE_OBSERVED' for d in drafts),'unknown_uniqueness':sum(d.answer_ambiguity_status=='UNKNOWN_INCOMPLETE_GRAPH' for d in drafts),'unverified':len(drafts),'input_sha256':hashes}
    reasons={'primary_reason_counts':dict(sorted(counts.items())),'candidates':results}
    table='\n'.join(f'| `{k}` | {v} |' for k,v in sorted(counts.items()))
    analysis=f'''# Phase 04B — Phân tích loại chuỗi\n\nPhase 04A dựa vào nhãn heuristic `SEMANTICALLY_PLAUSIBLE`: chỉ 2 trong 793 chuỗi 2–3 hop có nhãn này; một bị loại do mâu thuẫn nơi sinh. Nhãn `SEMANTICALLY_AMBIGUOUS` không đồng nghĩa sai cấu trúc. Chuỗi nguồn Thăng Long riêng cũng có mâu thuẫn. Từ đó Phase 04A còn 1 mẫu.\n\nTập phân tích gồm {len(results)} chuỗi phân biệt: 793 từ Phase 03B và một chuỗi source-first; 38 evidence-first đều trùng ID Phase 03B. Mỗi chuỗi không chọn có đúng một lý do chính theo thứ tự kiểm tra trong mã; lý do thứ cấp chỉ là cảnh báo, không cộng vào tổng loại. File JSON ghi từng ID. Không có bằng chứng không bị gọi là mâu thuẫn hay sai cấu trúc.\n\n| Lý do chính | Số chuỗi |\n|---|---:|\n{table}\n\n- A: {sum(counts.values())} chuỗi không được chọn theo chính sách pilot (bao gồm các trường hợp giới hạn template và lặp; không đồng nghĩa không phù hợp về bản chất).\n- B: {len(drafts)} chuỗi có thể làm draft nhưng chưa đủ điều kiện gold.\n- C: 0 chuỗi được khẳng định sẵn sàng review đầy đủ; các draft cần kiểm tra chứng cứ trước, đây là phân loại bảo thủ chứ không phải kết luận không thể review.\n\nCác pattern thiếu template được gộp với pattern chưa có quy tắc ngữ nghĩa; không khẳng định từng pattern chắc chắn sai. Thứ tự kiểm tra quyết định lý do chính, không suy ra tần suất nguyên nhân duy nhất.\n'''
    examples='\n\n'.join(f"**{i}. {d.question}** Đáp án: {d.answer}.\n\n"+'\n'.join(f'- {q} → {a}' for q,a in zip(d.subquestions,d.intermediate_answers)) for i,d in enumerate(drafts[:5],1)) or 'Không có mẫu đủ điều kiện.'
    report=f'''# Phase 04B — Pilot QA\n\nCó {len(drafts)} bản nháp trên {len(results)} chuỗi được xem xét. Tất cả `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`; không có gold hay dữ liệu phát hành. Phân bố hop: `{stats['hop_counts']}`; pattern: `{stats['relation_patterns']}`. Số mẫu đủ chứng cứ đã xác minh: 0; cần bổ sung/kiểm tra bằng chứng: {stats['insufficient_evidence']}; nhiều đáp án đã quan sát: {stats['multiple_observed_answers']}; chưa chứng minh tính duy nhất: {stats['unknown_uniqueness']}.\n\nMẫu nơi mất Nguyễn Du giữ lại khi vượt kiểm tra cạnh/đáp án/mâu thuẫn. Evidence P20 là Wikipedia revision 75588684, wikitext dòng 12 `death_place = [[Huế]]`; bộ 03D vẫn gắn `AMBIGUOUS_EVIDENCE`, chưa có người xác minh. Không truy xuất mạng mới.\n\n## Ví dụ\n\n{examples}\n\n## Quy tắc và giới hạn\n\nCác template dựa trên P50→P20, P131→P36, P131→P30 và quy tắc ba hop P50→P20→P17 chỉ khi có chuỗi tương ứng. Kiểm tra hướng cạnh, endpoint, conflict ID, shortcut; giới hạn tối đa 3 mỗi pattern, tối đa 20 tổng. Nhãn ngữ nghĩa chỉ là khả dụng cho nghiên cứu, thời gian UNKNOWN và bằng chứng thiếu/mơ hồ vẫn là cảnh báo. Không xác nhận không có mâu thuẫn ngoài dữ liệu; đồ thị không đầy đủ. QADraft độc lập với QASample; phương thức chiếu trả về QASample `pending` cùng bản metadata đầy đủ để không làm mất provenance, không phải xuất gold.\n\nPhân tích và từng lý do ở `docs/phase04b_rejection_analysis.md` và `data/processed/qa_rejection_reasons_04b.json`. Kết quả pytest sẽ được ghi sau kiểm thử.\n'''
    contents=[data,jsontext(stats),jsontext(reasons),analysis,report]
    run=Path('data/processed/runs')/('phase04b_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));run.mkdir(parents=True,exist_ok=False)
    create(run/'manifest.json',jsontext({'input_sha256':hashes,'output_sha256':{p:hashlib.sha256(s.encode('utf8')).hexdigest() for p,s in zip(OUTPUTS,contents)}}))
    for p,s in zip(OUTPUTS,contents): create(p,s);create(run/Path(p).name,s)
    print(jsontext(stats));print('run_directory:',run)
if __name__=='__main__':main()
