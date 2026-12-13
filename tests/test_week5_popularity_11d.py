import pathlib,hashlib,json,collections
from src.week5_popularity_11c import make_index
from src.week5_popularity_11d import extract_spans,optimized,reference

def test_legacy_and_strict_independent():
 m={'Q1':{'label_vi':'Hà Nội','aliases_vi':['Thủ đô Hà Nội']},'Q2':{'label_vi':'Việt Nam','aliases_vi':[]},'Q3':{'label_vi':'Hà Nội','aliases_vi':[]}}
 a,_=make_index(m);pairs={'Q1':[('Q2',0)]}
 text='Hà Nội thuộc Việt Nam';assert optimized(extract_spans(text,a,'legacy'),pairs,'legacy')=={0};assert optimized(extract_spans(text,a,'strict'),pairs,'strict')==set()

def test_distinct_span_and_count_once():
 m={'Q1':{'label_vi':'thủ đô','aliases_vi':[]},'Q2':{'label_vi':'thủ đô Hà Nội','aliases_vi':[]}}
 a,_=make_index(m);p={'Q1':[('Q2',0)]};h=extract_spans('thủ đô Hà Nội',a,'strict');assert optimized(h,p,'strict')==set();assert optimized(h,p,'legacy')=={0}
 m={'Q1':{'label_vi':'Hà Nội','aliases_vi':['Thủ đô Hà Nội']},'Q2':{'label_vi':'Việt Nam','aliases_vi':['Nước Việt Nam']}};a,_=make_index(m);h=extract_spans('Thủ đô Hà Nội thuộc Nước Việt Nam',a,'strict');assert optimized(h,p,'strict')=={0}

def test_equal_reference_on_real_pilot_examples():
 m={x['qid']:x for x in map(json.loads,pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl').read_text(encoding='utf8').splitlines())};a,_=make_index(m)
 rows=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl').read_text(encoding='utf8').splitlines()];p=collections.defaultdict(list)
 for i,r in enumerate(rows):p[r['subject_qid']].append((r['object_qid'],i))
 v=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11c_20261210/validation_cases.jsonl').read_text(encoding='utf8').splitlines()]
 for x in v:
  for policy in ('legacy','strict'):
   h=extract_spans(x['old_sentence'],a,policy);assert optimized(h,p,policy)==reference(h,rows,policy)

def test_sample_unchanged():
 p=pathlib.Path('data/week5/runs/prompt11a_20261209/sample.jsonl');assert hashlib.sha256(p.read_bytes()).hexdigest()=='b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521'

def test_dual_matches_individual_on_real_cases():
 from src.week5_popularity_11d import extract_dual
 meta={x['qid']:x for x in map(json.loads,pathlib.Path('data/week5/runs/prompt11b_20261209/entity_metadata.jsonl').read_text(encoding='utf8').splitlines())};a,_=make_index(meta)
 cases=[json.loads(x) for x in pathlib.Path('data/week5/runs/prompt11c_20261210/validation_cases.jsonl').read_text(encoding='utf8').splitlines()]
 for x in cases:
  l,s=extract_dual(x['old_sentence'],a)
  assert dict(l)==dict(extract_spans(x['old_sentence'],a,'legacy')) and dict(s)==dict(extract_spans(x['old_sentence'],a,'strict'))

def test_benchmark_3000_has_no_reference_disagreement():
 b=json.loads(pathlib.Path('data/week5/runs/prompt11d_20261210/benchmark.json').read_text(encoding='utf8'));assert b['pages']==3000 and b['reference_disagreements']=={'legacy':0,'strict':0} and not b['complete']

def test_dual_and_separate_3000_counts_identical():
 p=pathlib.Path('data/week5/runs/prompt11d_20261210');a=json.loads((p/'benchmark.json').read_text(encoding='utf8'));b=json.loads((p/'dual/benchmark.json').read_text(encoding='utf8'))
 assert a['counts']==b['counts'] and a['sentences']==b['sentences'] and a['pages']==b['pages']==3000
 assert b['reference_disagreements']=={'legacy':0,'strict':0} and not b['complete']

def test_eight_reviews_distinguish_unresolved():
 p=pathlib.Path('data/week5/runs/prompt11d_20261210/validation_review.jsonl');x=[json.loads(z) for z in p.read_text(encoding='utf8').splitlines()]
 assert len(x)==8 and sum(z['review_verdict']=='UNVERIFIED' for z in x)==3 and all(z['pageid'] and z['original_wikitext'] for z in x)
