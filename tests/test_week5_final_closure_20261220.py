import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'data' / 'week5'
WORK = ROOT / 'work' / 'final_closure_20261220'

def read(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines() if line.strip()]

def test_closure_identity_covers_all_candidates_and_preserves_provenance():
    facts = read(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')
    states = read(WORK / 'identity_scoped.jsonl')
    unique = read(WORK / 'unique_scoped.jsonl')
    assert {r['fact_id'] for r in states} == {r['fact_id'] for r in facts}
    assert len(states) == len(facts)
    both = [r for r in states if r['identity_status'] == 'both']
    assert sum(len(r['provenance']) for r in unique) == len(both)
    assert {p['fact_id'] for r in unique for p in r['provenance']} == {r['fact_id'] for r in both}
    assert all(not r['global_dedup_complete'] for r in unique)

def test_source2_formation_dedup_is_not_entire_source():
    rows = read(WORK / 'source2_province_unique.jsonl')
    assert len(rows) == 52
    assert len({(r['subject_id'], r['relation'], r['object_id']) for r in rows}) == 52
    assert all(r['provenance'] for r in rows)

def test_new_resolution_repairs_and_scope_questions():
    facts = {r['fact_id']: r for r in read(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')}
    for res, clause, n in [('1683', '078', 6), ('1665', '063', 4), ('1660', '066', 4), ('1660', '089', 6)]:
        ids = [k for k in facts if k.startswith(f'S1-{res}-{clause}-origin-closure-')]
        assert len(ids) == n
        assert all(facts[k]['check_result'] == 'UNVERIFIED' and facts[k]['quote'] for k in ids)
    for res in ['1659', '1667', '1680', '1683', '1665', '1677', '1678', '1673', '1662', '1687', '1686', '1668', '1664', '1685', '1656', '1660', '1671']:
        path = (ROOT / 'work' / 'intensive_20261220' if res == '1659' else WORK) / f'nq{res}_extraction_decision.json'
        decision = json.loads(path.read_text(encoding='utf8'))
        assert decision['extraction_status'] == 'EXTRACTION_COMPLETE'
        assert decision['entity_resolution_status'] == 'PARTIAL'
    assert len(read(WORK / 'renamed_identity.jsonl')) == 2
    assert len(read(WORK / 'nq1687_malformed_quarantine.jsonl')) == 3
    batch = json.loads((WORK / 'nq1656_batch_added.json').read_text(encoding='utf8'))
    assert len(batch['clauses']) == 30 and len(batch['added_fact_ids']) == 199


def test_source3_formation_dates_have_separate_legal_support():
    facts = {r['fact_id']: r for r in read(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')}
    reviewed = read(WORK / 'source3_new_ministry_identity.jsonl')
    assert len(reviewed) == 2 and len({r['object_id'] for r in reviewed}) == 2
    for row in reviewed:
        fact = facts[row['fact_id']]
        assert fact['effective_date'] == '2025-03-01'
        assert fact['passed_date'] == '2025-02-18'
        assert row['status'].endswith('C2_NOT_ASSESSED')
        assert row['evidence']


def test_source5_langson_retains_official_date_and_uncertainty():
    facts = {r['fact_id']: r for r in read(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')}
    fact = facts['S5-2025-LANGSON-CHUTICH']
    identity = read(WORK / 'source5_langson_identity.jsonl')[0]
    assert fact['effective_date'] == '2025-10-24'
    assert fact['check_result'] == 'UNVERIFIED'
    assert fact['intermediate_values'] is None
    assert identity['subject_id'] == 'VN-NEW-5000016'


def test_source5_summary_includes_reviewed_langson_candidate():
    import importlib.util
    spec = importlib.util.spec_from_file_location('week5_final_summary', ROOT / 'delivery_current' / 'summary.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.calculate()
    assert result['source5_endpoint_review']['UPDATED_CANDIDATE'] == 4
    assert result['source5_verified_date_in_reviewed_scope'] == 3
