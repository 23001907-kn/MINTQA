import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'data' / 'week5'
WORK = ROOT / 'work' / 'intensive_20261220'

def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines() if line.strip()]

def test_official_annex_has_unique_codes_and_expected_coverage():
    annex = json.loads((WORK / 'nso_annex_parsed.json').read_text(encoding='utf8'))
    assert len(annex['headings']) == 34
    assert len(annex['records']) == 3321
    codes = [r['administrative_code'] for r in annex['records']]
    assert len(set(codes)) == len(codes)
    assert all(len(code) == 5 and code.isdigit() for code in codes)
    assert any(r['administrative_code'] == '06994' and 'Vân Đồn' in r['official_name'] for r in annex['records'])
    assert any(r['administrative_code'] == '20941' and 'Trà Tập' in r['official_name'] for r in annex['records'])

def test_candidate_mapping_preserves_qids_and_distinct_2025_scope():
    candidates = {r['fact_id']: r for r in jsonl(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')}
    states = jsonl(WORK / 'fact_identity_all.jsonl')
    assert len(states) == 13491
    quarantined = {r['fact_id'] for r in jsonl(ROOT / 'work' / 'final_closure_20261220' / 'nq1687_malformed_quarantine.jsonl')}
    assert {r['fact_id'] for r in states} - set(candidates) == quarantined
    both = [r for r in states if r['subject_global_id'] and r['object_global_id']]
    assert len(both) == 3136
    assert all(candidates[r['fact_id']]['relation'] == 'thuộc cấp tỉnh' for r in both)
    assert all(r['qid_verification_status'] == 'NOT_ASSESSED_IN_THIS_BATCH' for r in states)
    assert all(r['semantic_dedup_status'] == 'GLOBAL_UNRESOLVED' for r in states)
    assert all(r['benchmark_verification_status'] == candidates[r['fact_id']]['check_result'] for r in states if r['fact_id'] in candidates)

def test_scoped_dedup_retains_every_fact():
    dedup = jsonl(WORK / 'dedup_2025_parent_scope.jsonl')
    assert len(dedup) == 3136
    assert len({(r['subject_global_id'], r['relation'], r['object_internal_id']) for r in dedup}) == len(dedup)
    assert all(r['old_fact_ids'] == [r['representative_fact_id']] for r in dedup)
    assert all(r['global_dedup_status'] == 'NOT_COMPLETE' for r in dedup)

def test_secondary_crosswalk_remains_reference_only():
    rows = jsonl(WORK / 'crosswalk_matched_reference.jsonl')
    assert len(rows) == 9150
    assert len({r['fact_id'] for r in rows}) == len(rows)
    assert all(r['status'] == 'REFERENCE_MATCH_NOT_OFFICIAL_PROOF' for r in rows)

