import json,pathlib,hashlib,random,collections,re
P=pathlib.Path(__file__).resolve().parent; B=P.parent/'week5_source_completeness_20261212'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
facts=read(P/'candidate_facts.jsonl');short=read(P/'candidate_facts_20_fields.jsonl');reviews=read(P/'sample_reviews_updated.jsonl');old=read(B/'sample_reviews_updated.jsonl');pop=read(P/'popularity_results.jsonl')
assert len(facts)==len(short)==11810 and len({x['fact_id'] for x in facts})==len(facts) and all(len(x)==20 for x in short)
new=[x for x in facts if x['fact_id'].startswith('S1-1669-') and '-origin-sourcecheck-' in x['fact_id']]
expected={8:7,9:6,10:5,11:5,13:4,14:7,15:3,16:5,17:8,18:5,19:4,20:4,21:4}
assert len(new)==67 and collections.Counter(x['provenance'][0]['clause'] for x in new)==expected
assert all(x['check_result']=='UNVERIFIED' and not x['in_sample'] and x['subject_qid'] is None and x['object_qid'] is None for x in new)
assert any(x['original_fact']['scope']=='một phần diện tích tự nhiên; không nêu dân số' for x in new)
assert len(reviews)==77 and reviews==old and collections.Counter(x['verdict'] for x in reviews)=={'PASS':3,'UNVERIFIED':74}
assert len(pop)==1000 and hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((B/'popularity_results.jsonl').read_bytes()).digest()
replay=json.loads((P/'sample_replay_audit.json').read_text(encoding='utf8'))
for sid in '1234567':
 ids=sorted(x['fact_id'] for x in facts if sid in x['source_ids']);chosen=sorted(random.Random(20261204).sample(ids,min(30,len(ids))))
 assert replay[sid]['replay_ids_provisional']==chosen and replay[sid]['universe_n']==len(ids)
assert not replay['1']['same_sample'] and replay['1']['overlap']==4
assert all(replay[s]['same_sample'] for s in '234567')
summary=json.loads((P/'summary.json').read_text(encoding='utf8'));assert summary['total_unique_fact_ids']==11810
assert all(x['wilson95'] is None and x['projected_yield'] is None for x in summary['rows'] if x['source_id']=='1')
assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
coverage=json.loads((B/'source1_resolution_coverage.json').read_text(encoding='utf8'))
for x in coverage:
 if x['resolution']=='1669':
  x['extracted_new_facts']+=67;x['coverage_status']='PARTIAL';x['missing']='Khoản 8–11 và 13–21 đã trích 67 quan hệ mới; các khoản khác và trùng ngữ nghĩa chưa kiểm đầy đủ.'
(P/'source1_resolution_coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS 67 source triples, scope, fixed prior sample, seed replay 7 sources, QID, 20 fields, popularity, Wilson and PDF.')
