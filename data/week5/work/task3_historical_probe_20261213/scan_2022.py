import pathlib,sys,hashlib,json
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts import week5_popularity_11e as e
P=pathlib.Path('data/week5/work/task3_historical_probe_20261213')
D=P/'viwiki-20220501-pages-articles.xml.bz2'
if not D.is_file():raise SystemExit('Dump 2022 chưa tải xong; không quét bản .part như corpus hoàn chỉnh')
h=hashlib.sha1()
with D.open('rb') as f:
 for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
if h.hexdigest()!='0aa4b92bcc0dc3b6d2cea058e75184fcc7a1c6c8':raise SystemExit('SHA1 dump sai; dừng')
e.D=D;e.EXPECTED_DUMP=e.sha(D);e.NS='{http://www.mediawiki.org/xml/export-0.10/}'
out=P/'scan';out.mkdir(exist_ok=True)
m={'snapshot':'2022-05-01','url':'https://archive.org/details/viwiki-20220501','sha1':h.hexdigest(),'sha256':e.EXPECTED_DUMP,'namespace':e.NS,'sample_sha256':e.sha(e.S),'alias_sha256':e.sha(e.M),'limitations':'Fallback trước T1 hơn hai năm rưỡi; alias hiện tại, không khẳng định khớp 2022 hay T1; co-mention không xác minh quan hệ.'}
manifest=out/'inputs.json'
if manifest.exists() and json.loads(manifest.read_text(encoding='utf8'))!=m:raise RuntimeError('metadata changed')
if not manifest.exists():manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
e.run(out,0,'--resume' in sys.argv)
