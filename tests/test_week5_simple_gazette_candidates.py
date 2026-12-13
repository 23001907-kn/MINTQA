import json
from pathlib import Path
from scripts.week5_source1_parser_experimental import parse, norm

P=Path('data/week5/work/source1_batch_stage_20261213_v2')

def test_gazette_simple_candidates_match_actual_clause_and_remain_unverified():
    rows=[json.loads(x) for x in (P/'simple_gazette_candidate_stage.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(rows)==84
    assert len({x['fact_id'] for x in rows})==len(rows)
    for row in rows:
        object_name=row['object'].split(' (trước sắp xếp;')[0]
        parsed=parse(row['quote'])
        assert parsed and norm(object_name).casefold() in {norm(x['object']).casefold() for x in parsed}
        assert row['check_result']=='UNVERIFIED' and row['in_sample'] is False
        assert row['effective_date']=='2025-06-16' and row['passed_date']=='2025-06-16'
        assert row['review']['government_operation_start']=='2025-07-01'
        assert row['subject_qid'] is None and row['object_qid'] is None
        assert row['provenance'][0]['article']==1