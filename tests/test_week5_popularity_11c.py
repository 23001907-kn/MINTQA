import json,pathlib,hashlib
import pytest
from src.week5_popularity_11c import normal,clean,make_index,spans,matched_pairs,reference_pairs

def meta():
 return {'Q1':{'label_vi':'Hà Nội','aliases_vi':['Thủ đô Hà Nội'],'viwiki_sitelink':None},'Q2':{'label_vi':'Việt Nam','aliases_vi':['Nước Việt Nam'],'viwiki_sitelink':None},'Q3':{'label_vi':'Hà Nội','aliases_vi':['Hà Nội xưa'],'viwiki_sitelink':None}}
def test_remove_citation_from_real_pilot():
 p=pathlib.Path('data/week5/runs/prompt11b_20261209/pilot_scan.json');examples=json.loads(p.read_text(encoding='utf8'))['examples'];item=examples['wikidata_87bc28003da62d03f7068948b372a9881e82f945519ac31631152a20ac9f1217'];assert item['title']=='Thành phố Hồ Chí Minh'
 snippet=item['sentence'];cleaned,_=clean('Văn xuôi.\n== Tham khảo ==\n*'+snippet+'\n== Lịch sử ==\nVăn xuôi còn lại.')
 assert snippet.strip() not in cleaned and 'Văn xuôi còn lại' in cleaned
def test_clean_wiki_and_refs():
 raw='Hà Nội là thủ đô [[Việt Nam]].<ref>Hà Nội Việt Nam</ref> Một câu tiếp.<ref name="n"/>\n{{Infobox|Hà Nội Việt Nam}}\n== Chú thích ==\n* Hà Nội Việt Nam\n== Văn hóa ==\nĐoạn chính.'
 text,_=clean(raw);assert text.count('Hà Nội')==1 and 'Việt Nam' in text and 'Một câu tiếp' in text and 'Đoạn chính' in text

def test_accents_ambiguous_and_boundary():
 a,_=make_index(meta()); assert normal('tại')!=normal('tai')
 assert 'Q1' not in spans('Hà Nội là thủ đô Việt Nam',a) # alias shared with Q3 removed
 assert 'Q2' not in spans('Việt Namxyz',a)
def test_one_span_not_two_entities_and_no_double_count():
 a,_=make_index({'Q1':{'label_vi':'thủ đô','aliases_vi':[]},'Q2':{'label_vi':'thủ đô Hà Nội','aliases_vi':[]}});hit=spans('thủ đô Hà Nội',a);p={'Q1':[('Q2',0)]};assert matched_pairs(hit,p)==set()
 a,_=make_index({'Q1':{'label_vi':'Hà Nội','aliases_vi':['Thủ đô Hà Nội']},'Q2':{'label_vi':'Việt Nam','aliases_vi':['Nước Việt Nam']}}); hit=spans('Thủ đô Hà Nội của Nước Việt Nam',a);assert matched_pairs(hit,p)=={0}
def test_optimized_equal_reference():
 a,_=make_index(meta());rows=[{'subject_qid':'Q1','object_qid':'Q2'},{'subject_qid':'Q3','object_qid':'Q2'}];p={'Q1':[('Q2',0)],'Q3':[('Q2',1)]}
 for sentence in ['Thủ đô Hà Nội của Việt Nam','Hà Nội xưa thuộc Việt Nam','Hà Nội ở đâu','Hà Nội Việt Namxyz']:
  h=spans(sentence,a);assert matched_pairs(h,p)==reference_pairs(h,rows)
def test_fixed_sample():
 b=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl').read_bytes();assert hashlib.sha256(b).hexdigest()=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'

def test_checkpoint_resume_without_double_counting():
 p=pathlib.Path('data/week5/runs/prompt11c_20261210');a=json.loads((p/'resume_check/checkpoint.json').read_text(encoding='utf8'));b=json.loads((p/'direct_check/checkpoint.json').read_text(encoding='utf8'))
 for key in ['pages','sentences','counts','errors','skipped_sections','examples']:assert a[key]==b[key]
 assert a['pages']==30 and a['complete'] is False

def test_authentic_wikitext_reference_and_image():
 cases=json.loads(pathlib.Path('data/week5/runs/prompt11c_20261210/actual_wikitext_cases.json').read_text(encoding='utf8'))
 assert all(x['pageid']=='39' and x['target'] in x['wikitext_line'] for x in cases)
 for x in cases:assert x['target'] not in clean(x['wikitext_line'])[0]
 assert 'Viện trợ của Mỹ' in clean(cases[0]['wikitext_line'])[0]

def test_reference_equivalence_on_recorded_pilot_sentences():
 p=pathlib.Path('data/week5/runs/prompt11c_20261210');cases=[json.loads(x) for x in (p/'validation_cases.jsonl').read_text(encoding='utf8').splitlines()]
 meta_rows=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl').read_text(encoding='utf8').splitlines()];a,_=make_index({x['qid']:x for x in meta_rows})
 facts={x['fact_id']:x for x in map(json.loads,pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl').read_text(encoding='utf8').splitlines())}
 for case in cases:
  f=facts[case['fact_id']];h=spans(case['old_sentence'],a);assert matched_pairs(h,{f['subject_qid']:[(f['object_qid'],0)]})==reference_pairs(h,[f])

def test_incomplete_no_official_zeros():
 rows=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11c_20261210/fact_pop_results.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(rows)==1000 and all(x['fact_pop_2026'] is None and x['status']!='zero_verified' for x in rows)
