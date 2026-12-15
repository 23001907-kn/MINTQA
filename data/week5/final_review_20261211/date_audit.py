import collections,json,pathlib,re
P=pathlib.Path('data/week5/final_review_20261211');a=json.loads((P/'source1_legal_date_audit.json').read_text(encoding='utf8'));facts={x['fact_id']:x for x in [json.loads(l) for l in (P/'candidate_facts.jsonl').open(encoding='utf8') if l.strip()]};out=[]
for doc in a['documents']:
 by=collections.defaultdict(list)
 for fid in doc['fact_ids']:by[facts[fid]['relation']].append(facts[fid])
 for relation,rows in by.items():
  number=doc['resolution'];url_supported=sum(bool(re.search(r'(?<!\d)'+number+r'(?!\d)',x.get('doc_url') or '')) for x in rows)
  out.append({'resolution':number,'relation':relation,'facts':len(rows),'fact_ids':[x['fact_id'] for x in rows],'url_contains_resolution_number':url_supported,'url_not_confirmed':len(rows)-url_supported,'registry_url':doc['registry_url'],'source_text':doc['source_text'],'document_issue_date_registry':doc['passed_or_issued_date_registry'],'effective_clause':doc['document_effective_clause'],'operation_clause':doc['operation_clause'],'fact_relation_effective_date':None,'reason':'Clause proves document legal effect and administrative operation dates, but individual source mapping, relation timing and ambiguous identities require verification.'})
(P/'source1_relation_date_groups.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
r=P/'sample_reviews.jsonl';rows=[json.loads(x) for x in r.open(encoding='utf8')]
for x in rows:x['next_actions']={k:v for k,v in x['next_actions'].items() if k in x['missing_conditions']}
with r.open('w',encoding='utf8') as f:
 for x in rows:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
print('groups',len(out),'facts',sum(x['facts'] for x in out),'url number corroborated',sum(x['url_contains_resolution_number'] for x in out),'not corroborated',sum(x['url_not_confirmed'] for x in out))