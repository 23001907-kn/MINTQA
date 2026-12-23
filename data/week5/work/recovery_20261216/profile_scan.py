import cProfile, pathlib, pstats, sys, json
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts import week5_popularity_11e as scan
base=pathlib.Path('data/week5/work/task3_historical_probe_20261213')
scan.D=base/'viwiki-20220501-pages-articles.xml.bz2'
scan.NS='{http://www.mediawiki.org/xml/export-0.10/}'
scan.EXPECTED_DUMP=json.loads((base/'scan/inputs.json').read_text(encoding='utf8'))['sha256']
out=pathlib.Path('data/week5/work/recovery_20261216/profile_scan_200')
with cProfile.Profile() as prof: scan.run(out,200,False)
prof.dump_stats('data/week5/work/recovery_20261216/profile_scan_200.prof')
pstats.Stats(prof).strip_dirs().sort_stats('cumulative').print_stats(30)
