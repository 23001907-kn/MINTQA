from pathlib import Path
p=Path('scripts/week5_build_working_candidates.py');s=p.read_text(encoding='utf8').replace('import pathlib,json,hashlib,collections,os','import pathlib,json,hashlib,collections,os,re')
needle="assert len(additions)==108,(len(additions),sorted(additions))\n"
insert='''assert len(additions)==108,(len(additions),sorted(additions))
# The commune relation is effective on 1 July; preserve the 16 June decree date separately.
dates=json.loads((P/'gazette_legal_dates.json').read_text(encoding='utf8'))
clause_keys={(x['resolution'],int(x['clause'])) for x in rows(P/'gazette_clause_comparison_v3.jsonl') if x['status'] not in ('EXTRA_OFFICIAL_CLAUSE','KNOWN_SOURCE_CONFLICT')}
date_corrected=0
for r in orig.values():
 if str(r.get('source_id'))!='1' or r.get('label')!='New' or r.get('relation')!='hình thành từ' or r.get('effective_date')!='2025-06-16':continue
 m=re.match(r'^(?:S1-)?(16\\d\\d)-(?:1-)?(\\d{3})(?:-|$)',r['fact_id'],re.I)
 if not m or (m[1],int(m[2])) not in clause_keys:continue
 evidence=dates.get(m[1])
 if not evidence or not evidence.get('operation_2025_07_01') or not evidence.get('effective_from_passed') or evidence.get('passed_matches')!=[['16','6','2025']]:continue
 r['effective_date']='2025-07-01'
 r['fact_date_provenance']={'source':'signed Gazette and week-5 scope','resolution':m[1],'clause':int(m[2]),'document_effective_date':'2025-06-16','document_passed_date':'2025-06-16','administrative_operation_date':'2025-07-01','gazette_file':evidence['gazette_file'],'gazette_sha256':evidence['gazette_sha256'],'caveat':'Date alignment does not establish validity of identity, relation, Wikidata or New label.'}
 date_corrected+=1
'''
assert needle in s;s=s.replace(needle,insert)
s=s.replace("'working_ids':len(orig),'quarantined'", "'working_ids':len(orig),'source1_fact_dates_corrected':date_corrected,'quarantined'")
p.write_text(s,encoding='utf8')