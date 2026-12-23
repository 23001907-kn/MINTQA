import json,pathlib,collections
p=pathlib.Path('data/week5/delivery_current/popularity_results.jsonl');rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()];print('facts',collections.Counter(r['bot_stub'] for r in rows));print('subjects',collections.Counter({r['subject_qid']:r['bot_stub'] for r in rows}.values()))
