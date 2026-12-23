import collections,json,pathlib,re,unicodedata
P=pathlib.Path('data/week5'); O=P/'work/sprint06_20261218'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
def norm(s):return re.sub(r'[^\w]','',re.sub(r'\([^)]*\)','',unicodedata.normalize('NFC',s or '').casefold()))
f=read(P/'delivery_current/candidate_facts_20_fields.jsonl');tri=read(P/'work/completion_sprint_20261217/source1_batch_clause_triage.jsonl');unchanged=read(P/'work/source1_batch_stage_20261213_v2/unchanged_unit_names_review.jsonl');coverage=json.loads((P/'runs/week5_completion_20261213/source1_resolution_coverage.json').read_text(encoding='utf8'));by=collections.defaultdict(list)
for x in f:
 if x['source_id']=='1':by[x['subject']].append(x)
rows=[];stats=collections.defaultdict(collections.Counter)
for q in tri:
 res=q['resolution'];cl=q['clause'];sub=q.get('subject');facts=by[sub] if sub else [];parents=[x for x in facts if x['relation']=='thu\u1ed9c c\u1ea5p t\u1ec9nh'];origin=[x for x in facts if x['relation']=='h\u00ecnh th\u00e0nh t\u1eeb'];z={'resolution':res,'clause':cl,'subject':sub,'source_quote':q.get('quote'),'parent_ids':[x['fact_id'] for x in parents],'origin_ids':[x['fact_id'] for x in origin],'parser_status':q.get('status')};stats[res]['clauses']+=1
 if 'expected_scopes' not in q:z.update(status='MANUAL_SPECIAL',expected_count=None,missing=[],extra=[]);stats[res]['manual_special']+=1
 else:
  a=collections.Counter(norm(x['object']) for x in q['expected_scopes']);b=collections.Counter(norm(x['object']) for x in origin);z.update(status='NAME_COUNT_MATCH' if a==b else 'MANUAL_TEXT_DIFF',expected_count=sum(a.values()),missing=list((a-b).elements()),extra=list((b-a).elements()));stats[res]['text_diff']+=int(a!=b)
 if sub and len(parents)!=1:stats[res]['parent_count_not_one']+=1
 rows.append(z)
decisions={}
for path in [P/'work/final_execution_20261217/nq1655_extraction_decision.json',P/'work/completion_sprint_20261217/nq1657_extraction_decision.json',P/'work/completion_sprint_20261217/nq1670_extraction_decision.json',P/'work/sprint02_20261217/nq1661_extraction_decision.json',P/'work/sprint02_20261217/nq1675_extraction_decision.json',P/'work/sprint05_20261218/nq1654_extraction_decision.json',P/'work/sprint05_20261218/nq1658_extraction_decision.json',P/'work/sprint05_20261218/nq1681_extraction_decision.json',P/'work/sprint06_20261218/nq1684_extraction_decision.json',P/'work/sprint06_20261218/nq1663_extraction_decision.json',P/'work/sprint06_20261218/nq1666_extraction_decision.json',P/'work/sprint06_20261218/nq1682_extraction_decision.json',P/'work/sprint06_20261218/nq1672_extraction_decision.json',P/'work/sprint06_20261218/nq1674_extraction_decision.json']:
 d=json.loads(path.read_text(encoding='utf8'));decisions[d['resolution'][:4]]=str(path)
report=[]
for c in coverage:
 res=c['resolution'];u=[x for x in unchanged if x['resolution']==res];x={'resolution':res,'province':c['province'],'status':'EXTRACTION_COMPLETE' if res in decisions else 'PARTIAL','decision_evidence':decisions.get(res),'automated_clause_counts':dict(stats[res]),'unchanged_names':[z['locality_name'] for z in u],'updated_candidate_ids':[z['fact_id'] for z in f if z['fact_id'].startswith('S1-'+res+'-UPD-')],'limitations':['Automated name matching removes qualifiers and cannot prove identity or scope.','Manual specials and source conflicts require clause evidence.']}
 if res=='1655':x['limitations'].append('1655 uses a separate signed clause audit; not included in this parser triage.')
 report.append(x)
(O/'automated_clause_reconciliation.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');(O/'automated_resolution_reconciliation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print('resolutions',len(report),'complete',len(decisions),'clauses',len(rows))
