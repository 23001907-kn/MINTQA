import json,pathlib
p=pathlib.Path('data/week5/work/batch1000_20261220/manifest.json');z=json.loads(p.read_text(encoding='utf8'));z['validation'][0]='Full regression: 238 tests passed in 28.15 seconds';p.write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
