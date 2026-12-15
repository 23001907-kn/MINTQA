"""Run unchanged 11E lexical matcher on verified 2026-03-01 fallback dump."""
import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts import week5_popularity_11e as e
D=pathlib.Path('data/week5/work/task3_dump_20260301/viwiki-20260301-pages-articles.xml.bz2')
O=pathlib.Path('data/week5/work/task3_scan_20260301')
if not D.is_file():raise SystemExit('Verified dump missing')
e.D=D;e.EXPECTED_DUMP=e.sha(D)
O.mkdir(parents=True,exist_ok=True)
manifest=O/'inputs.json'
inputs={'dump_sha256':e.EXPECTED_DUMP,'snapshot':'2026-03-01','source_url':'https://dumps.wikimedia.org/viwiki/20260301/viwiki-20260301-pages-articles.xml.bz2','note':'Fallback snapshot ~14 months after T1, not T1; current alias metadata retained for comparison to 2026-11-01.','pipeline':'scripts.week5_popularity_11e','sample_sha256':e.sha(e.S),'alias_sha256':e.sha(e.M)}
if manifest.exists():
 if json.loads(manifest.read_text(encoding='utf8'))!=inputs:raise RuntimeError('inputs changed')
else:manifest.write_text(json.dumps(inputs,ensure_ascii=False,indent=2),encoding='utf8')
e.run(O,0,'--resume' in sys.argv)
