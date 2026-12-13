"""Conservative evidence-gated temporal-label and VI-UPD validation."""
from datetime import date
import re
T1=date(2024,12,31); T2=date(2025,12,31)
CONDITIONS=('C1','C2','C3','C4','C5')
def parse_date(value):
    if not isinstance(value,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",value):return None
    try:return date.fromisoformat(value)
    except (TypeError,ValueError):return None
def date_status(value):
    x=parse_date(value)
    return 'UNVERIFIED' if x is None else ('PASS' if T1 < x <= T2 else 'FAIL')

def evaluate(record):
    tests=record.get('conditions',{});outcomes={};problems=[]
    for name in CONDITIONS:
        c=tests.get(name,{})
        if not isinstance(c,dict):c={}
        status=c.get('status','UNVERIFIED')
        if status not in ('PASS','FAIL','UNVERIFIED'):status='UNVERIFIED'
        if status in ('PASS','FAIL') and not c.get('evidence'):
            status='UNVERIFIED';problems.append(name+': evidence missing')
        outcomes[name]=status
    label=record.get('label')
    if label not in ('New','Updated','KG-new'):
        outcomes['C2']='UNVERIFIED';problems.append('label unresolved')
    event=parse_date(record.get('effective_date'))
    if label in ('New','KG-new'):
        if not (record.get('t1_statement_status')=='absent' and record.get('t1_revision_id') and record.get('property_mapping_verified') is True):
            if outcomes['C2']=='PASS':outcomes['C2']='UNVERIFIED'
            problems.append('historical absence/property not established')
        event_ok=bool(event and (T1 < event <= T2 if label=='New' else event<=T1))
    else:event_ok=bool(event and T1 < event <= T2)
    if not event_ok:
        if outcomes['C3']=='PASS':outcomes['C3']='UNVERIFIED'
        problems.append('fact event date not established in required window')
    if label=='Updated':
        old,new=record.get('old_value_T1'),record.get('new_value_T2')
        if not old or not new or old==new:
            if outcomes['C2']=='PASS':outcomes['C2']='UNVERIFIED'
            problems.append('distinct endpoint values require verification')
        if record.get('same_subject_relation_verified') is not True or record.get('single_value_verified') is not True or not record.get('evidence_T1') or not record.get('evidence_T2'):
            if outcomes['C2']=='PASS':outcomes['C2']='UNVERIFIED'
            problems.append('same identity, one-valued endpoints or endpoint evidence missing')
    if record.get('identity_verified') is not True and outcomes['C4']=='PASS':
        outcomes['C4']='UNVERIFIED';problems.append('entity identity not independently verified')
    if record.get('answer_unique_verified') is not True and outcomes['C5']=='PASS':
        outcomes['C5']='UNVERIFIED';problems.append('answer uniqueness not independently verified')
    verdict='FAIL' if 'FAIL' in outcomes.values() else 'PASS' if all(v=='PASS' for v in outcomes.values()) else 'UNVERIFIED'
    return {'conditions':outcomes,'verdict':verdict,'reasons':problems}

def validate_question(question,fact):
    issues=[]
    if fact.get('label')!='Updated' or fact.get('verdict')!='PASS':issues.append('fact not verified Updated')
    hops=question.get('hop_labels')
    if not isinstance(hops,list) or hops.count('U')!=1:issues.append('exactly one U required')
    if question.get('answer_unique_verified') is not True or not question.get('answer_uniqueness_evidence'):issues.append('unique answer unverified')
    if not question.get('answer') or question.get('answer')!=fact.get('new_value_T2'):issues.append('answer not verified T2 value')
    if not question.get('fact_id') or question.get('fact_id')!=fact.get('fact_id'):issues.append('fact support mismatch')
    return {'valid':not issues,'issues':issues}

def dedup_by_id(rows):
    merged={}
    for row in rows:
        fid=row['fact_id']
        if fid in merged:
            prev=merged[fid]
            for k in ('subject','relation','old_value_T1','new_value_T2'):
                if prev.get(k)!=row.get(k):raise ValueError('conflicting fact ID: '+fid)
            prev['source_ids']=sorted(set(prev.get('source_ids',[])+row.get('source_ids',[])))
        else:merged[fid]=dict(row)
    return list(merged.values())
def domain_statistics(questions):
    """Count verified question domains; unknown denominator is not zero percent."""
    accepted=[q for q in questions if q.get('status')=='VERIFIED']
    if not accepted:return {'denominator':0,'administrative_share':None,'personnel_share':None}
    def share(domain):
        return sum(domain in (q.get('domains') or []) for q in accepted)/len(accepted)
    return {'denominator':len(accepted),'administrative_share':share('hành chính'),'personnel_share':share('nhân sự')}