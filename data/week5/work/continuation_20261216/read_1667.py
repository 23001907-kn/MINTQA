import json,pathlib,fitz
r=next(json.loads(l) for l in pathlib.Path('data/week5/work/task1_bulk_source1_20261213/gazette_locator.jsonl').open(encoding='utf8') if '"resolution": "1667", "clause": 20' in l);d=fitz.open(r['gazette_file']);print(d[18].get_text()[-2500:]);print(d[19].get_text()[:1500])
