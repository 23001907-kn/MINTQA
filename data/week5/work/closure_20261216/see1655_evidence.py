import json,pathlib
for r in map(json.loads,pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2/legacy_1622_reconciled_current.jsonl').read_text(encoding='utf8').splitlines()):
 if '1655' in str(r) and 'Phường 6' in str(r):print(json.dumps(r,ensure_ascii=False)[:4000])
