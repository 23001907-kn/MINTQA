import pathlib,json,re,collections
p=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(s) for s in (p/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()]
out=[]
for x in rows:
 if x['status']!='EXTRA_OFFICIAL_CLAUSE':continue
 t=' '.join(x['official_clause_text'].split());m=re.search(r'(\d+)\s+(?:xã|phường|đơn vị hành chính cấp xã)\s+không thực hiện sắp xếp là\s+(.+?)(?:\.|$)',t,re.I)
 r={'resolution':x['resolution'],'summary_clause':x['clause'],'official_gazette_file':x['official_gazette_file'],'source_text':x['official_clause_text'],'declared_count':int(m[1]) if m else None,'names_text':m[2] if m else None,'status':'MANUAL_REVIEW_UNCHANGED_UNITS' if m else 'MANUAL_REVIEW_ALTERNATE_WORDING_OR_NONE','caveat':'Source summary only; no inference of old district, continued identity, change of superior authority or fact eligibility.'};out.append(r)
(p/'unchanged_units_summary_review.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(json.dumps({'summary_clauses':len(out),'exact_phrase':sum(x['declared_count'] is not None for x in out),'declared_units_in_matched_phrase':sum(x['declared_count'] or 0 for x in out),'alternative_or_none':sum(x['declared_count'] is None for x in out)},ensure_ascii=False))