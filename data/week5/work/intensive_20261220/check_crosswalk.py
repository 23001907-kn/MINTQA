import json,pathlib,collections,unicodedata,re
p=pathlib.Path('data/week5/work/intensive_20261220'); rows=[json.loads(s) for s in (p/'crosswalk_matched_reference.jsonl').read_text(encoding='utf8').splitlines()];norm=lambda s:unicodedata.normalize('NFC',s).casefold().strip();g=collections.defaultdict(set)
for x in rows:g[x['old_code_reference']].add((norm(x['old_name']),norm(x['district_reference']),norm(x['province_reference'])))
bad={k:list(v) for k,v in g.items() if len(v)>1};print('conflicting old codes',len(bad),'records',sum(1 for x in rows if x['old_code_reference'] in bad));print(list(bad.items())[:5])
