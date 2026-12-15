import pathlib,hashlib,json
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213/viwiki-20220501-pages-articles.xml.bz2.part');h=hashlib.sha256()
with p.open('rb') as f:
 for b in iter(lambda:f.read(8388608),b''):h.update(b)
print('partial_bytes',p.stat().st_size,'sha256',h.hexdigest())
z=json.load(open('data/week5/work/task13_execution_20261214/delivery_summary.json',encoding='utf8'));print('bot',z['popularity']['bot']);print('coverage',z['popularity']['coverage']);print('sample',[(s,d['pass'],d['fail'],d['unverified']) for s,d in z['historical_sample'].items()])
