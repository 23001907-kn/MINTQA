"""Re-evaluate stored rejected statements without issuing network requests."""
from collections import Counter
import csv
import json
from pathlib import Path
from src.collect_facts import parse_statement
from src.temporal import classify_statement


def audit(raw_dir: Path, output: Path) -> dict:
    entities = {}
    for file in sorted(raw_dir.glob('[0-9][0-9][0-9][0-9].json')):
        data = json.loads(file.read_text(encoding='utf8'))
        entities.update(data['response'].get('entities', {}))
    rows=[]
    for line in (raw_dir/'rejections.jsonl').read_text(encoding='utf8').splitlines():
        rejected=json.loads(line)
        if rejected['reason'] != 'missing_temporal_qualifier':
            continue
        q,p,sid=rejected['subject'],rejected['property'],rejected['statement_id']
        statements=entities.get(q,{}).get('claims',{}).get(p,[])
        statement=next((s for s in statements if s.get('id')==sid),None)
        if statement is None:
            rows.append({'statement_id':sid,'property_id':p,'previous_decision':'rejected','new_decision':'unavailable',
                         'temporal_class':'UNKNOWN','qualifiers_present':'','reason':'raw statement not found',
                         'candidate_eligibility':'unknown','qa_eligibility':'no'})
            continue
        fact,reason=parse_statement(q,p,statement,entities,rejected['domain'],'2026-11-19T09:52:24+00:00')
        rows.append({'statement_id':sid,'property_id':p,'previous_decision':'rejected',
                     'new_decision':'candidate' if fact else 'rejected',
                     'temporal_class':classify_statement(p,statement),
                     'qualifiers_present':','.join(sorted((statement.get('qualifiers') or {}).keys())),
                     'reason':reason or 'retained with temporal uncertainty; review required',
                     'candidate_eligibility':'yes' if fact else 'no','qa_eligibility':'no'})
    with output.open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['statement_id','property_id','previous_decision','new_decision','temporal_class','qualifiers_present','reason','candidate_eligibility','qa_eligibility'])
        writer.writeheader(); writer.writerows(rows)
    return {'records':len(rows),'decisions':dict(Counter(r['new_decision'] for r in rows)),
            'classes':dict(Counter(r['temporal_class'] for r in rows)),
            'reasons':dict(Counter(r['reason'] for r in rows))}
