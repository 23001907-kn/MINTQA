import json,pathlib
p=pathlib.Path('data/week5/work/batch5000_20261220/manifest.json');x=json.loads(p.read_text(encoding='utf8'));x['validation'][2]='Full regression: 238 tests passed in 29.16 seconds';p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
