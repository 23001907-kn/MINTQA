"""Append-only manual review validation; no automatic approvals."""
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import re


def validate_record(record, facts, chains, evidence, history):
    required=('review_id','target_type','reviewer_id','decision','reviewed_at','source_reference_ids','rationale','review_version')
    if any(k not in record or (k != 'source_reference_ids' and not record[k]) for k in required): raise ValueError('missing review field')
    if record['review_id'] in {x['review_id'] for x in history}: raise ValueError('duplicate review id')
    if record['decision'] not in {'APPROVED','REJECTED','NEEDS_CONTEXT','CONFLICTED'}: raise ValueError('invalid decision')
    try:
        dt=datetime.fromisoformat(record['reviewed_at'].replace('Z','+00:00'))
        if dt.tzinfo is None: raise ValueError('timezone required')
    except (ValueError,AttributeError,TypeError) as e: raise ValueError('invalid reviewed_at') from e
    typ=record['target_type']; target=record.get('fact_id') if typ=='fact' else record.get('chain_id') if typ=='chain' else None
    if target not in (facts if typ=='fact' else chains if typ=='chain' else {}): raise ValueError('unknown target')
    refs=record['source_reference_ids']
    if not isinstance(refs,list) or not all(isinstance(x,str) and x in evidence for x in refs): raise ValueError('invalid evidence references')
    if record['decision']=='APPROVED':
        for ref in refs:
            item=evidence[ref]; revision=item.get('source_revision_id'); url=item.get('source_url') or ''
            parsed=urlparse(url)
            wikipedia=(isinstance(revision,int) and not isinstance(revision,bool) and revision>0 and parsed.scheme=='https' and parsed.hostname=='vi.wikipedia.org' and parse_qs(parsed.query).get('oldid')==[str(revision)])
            ministry=(url=='https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm' and bool(re.fullmatch(r'[0-9a-f]{64}',str(item.get('source_content_hash','')))))
            if not (wikipedia or ministry): raise ValueError('invalid evidence revision or source hash')
        if not refs: raise ValueError('approval requires evidence provenance')
        if typ=='fact' and not any(evidence[x].get('fact_id')==target and evidence[x].get('evidence_passage') for x in refs):
            raise ValueError('fact approval requires matching source and passage')
        if typ=='chain':
            latest={}
            for old in history:
                if old.get('target_type')=='fact': latest[old.get('fact_id')]=old['decision']
            candidate=chains[target]
            fact_ids=candidate.get('fact_ids',[]) if isinstance(candidate,dict) else candidate.fact_ids
            if not fact_ids or any(latest.get(fid)!='APPROVED' for fid in fact_ids): raise ValueError('constituent fact not approved')
            if record.get('semantic_approval') is not True: raise ValueError('chain-level semantic approval required')
    prior=[x for x in history if x.get('target_type')==typ and x.get(typ+'_id')==target]
    if any(str(old['review_version'])==str(record['review_version']) for old in prior): raise ValueError('review version already exists')
    return True


def append_new_history(path: Path, records, facts, chains, evidence, prior_history=()):
    """Create a new history file; never overwrites an existing decision log."""
    history=[]
    for previous in prior_history:
        validate_record(previous,facts,chains,evidence,history)
        history.append(previous)
    for record in records:
        validate_record(record,facts,chains,evidence,history); history.append(record)
    with path.open('x',encoding='utf8') as stream:
        for record in history: stream.write(json.dumps(record,ensure_ascii=False,sort_keys=True)+'\n')


def qa_eligible(chain,history):
    # A reviewed evidence, temporal and policy release gate is not yet implemented.
    return False


def source_claim_evidence_catalog(claims):
    """Adapt source-native claims to review_import evidence references."""
    catalog={}
    for claim in claims:
        fact_id=claim['source_claim_id']; evidence_id='evidence:'+fact_id
        if evidence_id in catalog: raise ValueError('duplicate source claim')
        catalog[evidence_id]={'fact_id':fact_id,'source_url':claim['source_url'],
            'source_revision_id':claim.get('revision_id'), 'source_content_hash':claim.get('source_content_hash'),
            'evidence_passage':claim.get('original_source_text')}
    return catalog
