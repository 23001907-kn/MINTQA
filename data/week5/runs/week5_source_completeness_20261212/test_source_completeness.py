import json,pathlib,csv,re,collections,hashlib
P=pathlib.Path(__file__).resolve().parent;B=P.parent/'week5_targeted_completion_20261212'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
facts=read(P/'candidate_facts.jsonl');add=[x for x in facts if '-origin-sourcecheck-' in x['fact_id']]
assert len(add)==21 and collections.Counter(x['provenance'][0]['clause'] for x in add)=={34:5,61:3,62:7,63:6}
assert all(x['check_result']=='UNVERIFIED' and not x['in_sample'] for x in add)
q=[x['quote'] for x in add if x['provenance'][0]['clause']==34];assert all('xã xã Đông Hưng' in x for x in q)
x=[r for r in add if r['provenance'][0]['clause']==62 and 'Tân Thành' in r['object']];assert len(x)==2 and any(r['object'].startswith('xã ') for r in x) and any(r['object'].startswith('phường ') for r in x)
sample=read(P/'sample_reviews_updated.jsonl');prior=read(B/'sample_reviews_updated.jsonl')
assert len(sample)==77 and sample==prior and collections.Counter(x['verdict'] for x in sample)=={'PASS':3,'UNVERIFIED':74}
assert hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((B/'popularity_results.jsonl').read_bytes()).digest()
short=read(P/'candidate_facts_20_fields.jsonl');assert len(short)==11743 and len({x['fact_id'] for x in short})==len(short) and all(len(x)==20 for x in short)
counts=json.loads((P/'resolution1655_counts.json').read_text(encoding='utf8'));assert len(counts)==63 and sum(x['expected_origin_count_pdf_manual'] for x in counts)==185 and not any(x['delta'] for x in counts)
coverage=json.loads((B/'resolution_coverage.json').read_text(encoding='utf8'));table=[]
for c in coverage:
 n=c['resolution'];t=[r for r in facts if re.match(r'^(?:S1-)?'+n+r'-',r['fact_id'],re.I)]
 row={'resolution':n,'province':None,'expected_new_facts':248 if n=='1655' else None,'extracted_new_facts':sum(r['label']=='New' for r in t),'expected_updated_facts':1 if n=='1655' else None,'extracted_updated_facts':sum(r['label']=='Updated' for r in t),'missing':'Cần đối chiếu bộ ba, tên, danh tính, phạm vi phần còn lại và trùng ngữ nghĩa; các nghị quyết khác chưa đếm độc lập đầy đủ','duplicates':None,'coverage_status':'PARTIAL','evidence':c['signed_pdf']}
 row['province']=next((r['subject'].split(' (')[1].split(',')[0] for r in t if ' (' in r['subject'] and ',' in r['subject'].split(' (')[1]),None)
 if n=='1655':
  assert row['extracted_new_facts']==248 and row['extracted_updated_facts']==1
  row['missing']='Khớp số lượng 63 parent + 185 thành phần; còn đối chiếu từng ID cũ, phạm vi và trùng; chưa chứng minh coverage hoàn chỉnh.'
 table.append(row)
assert len(table)==34
(P/'source1_resolution_coverage.json').write_text(json.dumps(table,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
s=json.loads((P/'summary.json').read_text(encoding='utf8'));assert s['total_unique_fact_ids']==11743
assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
print('PASS sample 77; 21/21 extracted, 63 clause counts; duplicate source names separate; 20 fields; 34 coverage rows; PDF')
