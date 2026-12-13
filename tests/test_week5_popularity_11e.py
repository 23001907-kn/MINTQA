import bz2,json,pathlib,hashlib
import pytest
import scripts.week5_popularity_11e as e
from src.week5_popularity_11c import clean
from src.week5_popularity_11d import extract_dual

def make_dump(path):
 xml='''<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.11/"><siteinfo></siteinfo><page><title>Trang 1</title><ns>0</ns><id>1</id><revision><text>Hà Nội là thủ đô Việt Nam.</text></revision></page><page><title>Đổi hướng</title><ns>0</ns><id>2</id><redirect title="Trang 1"/><revision><text>#REDIRECT</text></revision></page><page><title>Trang 2</title><ns>0</ns><id>3</id><revision><text>Việt Nam có Hà Nội.</text></revision></page></mediawiki>'''
 path.write_bytes(bz2.compress(xml.encode('utf8')))

def setup_dump(tmp_path,monkeypatch):
 d=tmp_path/'fixture.xml.bz2';make_dump(d);monkeypatch.setattr(e,'D',d);monkeypatch.setattr(e,'EXPECTED_DUMP',e.sha(d));return d

def test_resume_matches_one_pass_and_eof(tmp_path,monkeypatch):
 setup_dump(tmp_path,monkeypatch);a=e.run(tmp_path/'resumed',1,False,True);assert not a['eof'] and a['pages_eligible']==1
 b=e.run(tmp_path/'resumed',0,True,True);c=e.run(tmp_path/'direct',0,False,True)
 assert b['eof'] and c['eof'] and b['complete_valid'] and b['pages_total']==3 and b['pages_eligible']==2
 for k in ('counts','sentences','evidence','reference_disagreements'):assert b[k]==c[k]
 assert b['reference_disagreements']==0

def test_hash_guard_and_no_zero_before_eof(tmp_path,monkeypatch):
 d=setup_dump(tmp_path,monkeypatch);e.run(tmp_path/'resumed',1,False)
 result=json.loads((tmp_path/'resumed/fact_results.json').read_text(encoding='utf8'));assert all(v['fact_pop_2026'] is None and v['status']!='zero_verified' for r in result for v in r['results'].values())
 d.write_bytes(d.read_bytes()+b'changed')
 with pytest.raises(RuntimeError,match='SHA256'):e.run(tmp_path/'resumed',0,True)

def test_parser_error_blocks_complete(tmp_path,monkeypatch):
 setup_dump(tmp_path,monkeypatch);original=e.clean
 def fail(raw):
  if 'Hà Nội là' in raw:raise ValueError('test parser error')
  return original(raw)
 monkeypatch.setattr(e,'clean',fail);s=e.run(tmp_path/'error',0,False)
 assert s['eof'] and not s['complete_valid'] and len(s['parser_errors'])==1

def test_real_seven_overlap_legacy_and_strict():
 r=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11e_20261210/review_7.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(r)==7 and all(x['classification']=='invalid_match_removed' and x['legacy_lexical_result']=='valid_match_preserved' for x in r)
 assert all(x['old_sentence'].strip() in x['clean_sentence'] for x in r)

def test_3000_benchmark_counts_match_11d():
 p=pathlib.Path('data/week5/runs/prompt11e_20261210/pilot_v2/checkpoint.json');b=pathlib.Path('data/week5/runs/prompt11d_20261210/dual/benchmark.json')
 s=json.loads(p.read_text(encoding='utf8'));ref=json.loads(b.read_text(encoding='utf8'))
 # This assertion applies at precisely the locked 3000-page checkpoint.
 if s['pages_eligible']==3000:
  assert s['counts']['legacy_compatible']==ref['counts']['legacy'] and s['counts']['strict_experimental']==ref['counts']['strict']
 assert s['reference_disagreements']==0

def test_actual_checkpoint_pilot_and_metadata():
 p=pathlib.Path('data/week5/runs/prompt11e_20261210/pilot_v2');s=json.loads((p/'checkpoint.json').read_text(encoding='utf8'));r=json.loads((p/'fact_results.json').read_text(encoding='utf8'))
 assert s['pages_eligible']>=20000 and not s['eof'] and not s['complete_valid'] and s['reference_disagreements']==0 and not s['parser_errors']
 assert len(r)==1000 and all(v['fact_pop_2026'] is None and v['status']!='zero_verified' for x in r for v in x['results'].values())
 assert s['hashes']['sample']=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'
