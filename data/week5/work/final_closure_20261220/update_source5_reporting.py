from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8').replace('Nguồn 5: 3/68 vị trí có bằng chứng hai mốc; 2 ngày sơ bộ.', 'Nguồn 5: 4/68 vị trí có bằng chứng hai mốc; 3 ngày sơ bộ.');p.write_text(s,encoding='utf8')
p=Path('tests/test_week5_final_closure_20261220.py');s=p.read_text(encoding='utf8')+'''

def test_source5_langson_retains_official_date_and_uncertainty():
    facts = {r['fact_id']: r for r in read(ROOT / 'delivery_current' / 'candidate_facts_20_fields.jsonl')}
    fact = facts['S5-2025-LANGSON-CHUTICH']
    identity = read(WORK / 'source5_langson_identity.jsonl')[0]
    assert fact['effective_date'] == '2025-10-24'
    assert fact['check_result'] == 'UNVERIFIED'
    assert fact['intermediate_values'] is None
    assert identity['subject_id'] == 'VN-NEW-5000016'
''';p.write_text(s,encoding='utf8')
