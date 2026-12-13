import ast,pathlib,json,hashlib,collections,re,unicodedata,ahocorasick
P=pathlib.Path('data/week5/runs/prompt11b_20261209');S=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl')
def read(n):return [json.loads(s) for s in (P/n).read_text(encoding='utf8').splitlines()]
def methods():
 t=ast.parse(pathlib.Path('scripts/week5_popularity_11b_pilot.py').read_text(encoding='utf8')); nodes=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in ('normal','isword','matches')];g={'unicodedata':unicodedata,'word':re.compile(r'[\w\u0300-\u036f]+',re.UNICODE),'tones':set('\u0300\u0301\u0303\u0309\u0323')};exec(compile(ast.Module(body=nodes,type_ignores=[]),'matcher','exec'),g);return g
def test_unicode_boundary_and_one_count():
 g=methods(); normal=g['normal'];a=ahocorasick.Automaton()
 for name,ids in [('Hà Nội',{'Q1'}),('thủ đô Hà Nội',{'Q1'}),('Việt Nam',{'Q2'})]:a.add_word(normal(name),(normal(name),ids))
 a.make_automaton();g['a']=a
 assert g['matches']('Thủ đô Hà Nội ở Việt Nam')=={'Q1','Q2'}
 assert g['matches']('Ha Noi ở Viet Nam')==set()
 assert 'Q1' not in g['matches']('Hà Nộing ở Việt Nam')
def test_sample_and_metadata():
 assert hashlib.sha256(S.read_bytes()).hexdigest()=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
 r=read('fact_pop_results.jsonl');m=read('entity_metadata.jsonl'); assert len(r)==1000 and len({x['fact_id'] for x in r})==1000
 assert sum(x['labels_available'] and not x['viwiki_sitelink_available'] for x in m)>0
 assert all(x['statement_provenance'] for x in r)
def test_partial_is_not_zero():
 r=read('fact_pop_results.jsonl');assert all(x['fact_pop_2026'] is None and x['t1_fact_pop'] is None for x in r)
 assert all(x['t1_status']=='snapshot_unavailable' for x in r)
 p=json.loads((P/'pilot_scan.json').read_text(encoding='utf8'));assert not p['complete'] and p['pages_scanned']==3000
 assert all(x>=0 for x in p['partial_match_counts_unverified'])
def test_stats_recomputable():
 r=read('fact_pop_results.jsonl');s=json.loads((P/'statistics.json').read_text(encoding='utf8'));assert len(r)==s['sample_facts']==s['na_2026']==1000
 assert sum(x['fact_pop_2026'] is not None for x in r)==s['computed_2026']==0
 assert s['facts_ambiguous_alias']==sum(x['status']=='identity_unresolved' for x in r)
def test_no_old_input_changes():
 m=json.loads(pathlib.Path('data/week5/runs/prompt11a_20261209/manifest.json').read_text(encoding='utf8'))
 assert hashlib.sha256(S.read_bytes()).hexdigest()==m['sample_sha256']
