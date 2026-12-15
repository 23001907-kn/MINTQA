import json,collections
x=[json.loads(l) for l in open('data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl',encoding='utf8')]
a=[v for v in x if v.get('source_id')=='1' and v.get('effective_date')=='2025-06-16'];print(collections.Counter(v.get('check_result') for v in a),sum(bool(v.get('in_sample')) for v in a))