"""History-backed, create-only gold input preview. Official release stays disabled."""
import argparse,hashlib,json
from pathlib import Path
from urllib.parse import unquote,urlparse
from src.evidence import parse_wikipedia_pages
from src.review_cli import load_jsonl,validate_batch,discover_history
from src.review_import import source_claim_evidence_catalog


def archive_checks(claims):
    """Verify saved bytes and source spans; return per-claim booleans."""
    ministry=Path('data/processed/runs/20261119T165546-03e-29c5c6ac/ministry_source.html')
    wiki=Path('data/processed/runs/20261119T101450-02d-c36cbc6a/wikipedia_response.json')
    from src.source_first import text_blocks
    body=ministry.read_bytes();blocks=text_blocks(body.decode('utf8'))
    pages=parse_wikipedia_pages(json.loads(wiki.read_text(encoding='utf8'))['response'])
    result={}
    for c in claims:
        if 'bvhttdl.gov.vn' in c['source_url']:
            result[c['source_claim_id']]=(hashlib.sha256(body).hexdigest()==c['source_content_hash'] and any(c['original_source_text'] in b for b in blocks))
        else:
            title=unquote(urlparse(c['source_url']).path.removeprefix('/wiki/')).replace('_',' ');page=pages.get(title)
            result[c['source_claim_id']]=bool(page and page['revision_id']==c['revision_id'] and hashlib.sha256(page['content'].encode('utf8')).hexdigest()==c['source_content_hash'] and c['original_source_text'] in page['content'])
    return result


def chain_integrity(chain, facts):
    ids=chain.get('fact_ids',[]); relations=chain.get('relation_path',[]); nodes=chain.get('entity_path',[])
    if not ids or len(set(ids))!=len(ids) or len(relations)!=len(ids) or len(nodes)!=len(ids)+1:return False
    if any(fid not in facts for fid in ids):return False
    for i,fid in enumerate(ids):
        fact=facts[fid]
        if nodes[i]!=fact.get('subject_id') or relations[i]!=fact.get('relation_id'):return False
        if i<len(ids)-1 and (not fact.get('object_id') or fact['object_id']!=nodes[i+1] or fact['object_id']!=facts[ids[i+1]].get('subject_id')):return False
    last=facts[ids[-1]]
    # Only the source-native, unlinked location shape is supported in this pilot.
    return (last.get('object_id') is None and nodes[-1] is None and bool(last.get('object_text'))
            and chain.get('answer_text')==last['object_text'] and len(set(x for x in nodes if x is not None))==len(nodes)-1)


def derive(claims,chains,history,authorized,provenance):
    """Derive eligibility solely from revalidated history and explicit approvals."""
    facts={c['source_claim_id']:c for c in claims};by_chain={c['chain_id']:c for c in chains};evidence=source_claim_evidence_catalog(claims)
    validate_batch([],facts,by_chain,evidence,history)
    latest={}; positions={}
    for index,r in enumerate(history):
        key=(r['target_type'],r.get(r['target_type']+'_id')); latest[key]=r; positions[key]=index
    approved=[r for r in history if r['decision']=='APPROVED']
    if any(r['reviewer_id'] not in authorized for r in approved):raise ValueError('approval reviewer not authorized')
    results=[]
    for chain in sorted(chains,key=lambda c:c['chain_id']):
        if not chain_integrity(chain,facts): continue
        ids=chain['fact_ids']; fact_reviews=[latest.get(('fact',fid)) for fid in ids]; cr=latest.get(('chain',chain['chain_id']))
        facts_ok=bool(ids) and all(r and r['decision']=='APPROVED' for r in fact_reviews)
        chain_ok=bool(cr and cr['decision']=='APPROVED' and cr.get('semantic_approval') is True and all(positions.get(('fact',fid),-1)<positions.get(('chain',chain['chain_id']),-1) for fid in ids))
        flags=('historical_accepted','answer_identity_accepted','conflict_resolved','temporal_accepted','answer_unambiguous')
        confirmations=bool(chain_ok and all(cr.get(k) is True for k in flags))
        refs=set(cr.get('source_reference_ids',[])) if cr else set()
        refs_ok=all('evidence:'+fid in refs for fid in ids)
        lineage_ok=all(provenance.get(fid) is True for fid in ids)
        eligible=bool(facts_ok and chain_ok and confirmations and refs_ok and lineage_ok)
        if not eligible: continue
        label=chain.get('answer_text')
        if not isinstance(label,str) or not label.strip():continue
        # This is a source-native identity accepted by the reviewer, never an asserted QID.
        token=hashlib.sha256((ids[-1]+'\x1f'+label).encode('utf8')).hexdigest()
        results.append({'chain_id':chain['chain_id'],'fact_ids':ids,'num_hops':len(ids),'relation_path':chain['relation_path'],
            'intermediate_answers':chain['entity_path'][1:-1],
            'answer':{'kind':'source_native_location','id':'source-location:'+token,'label_vi':label,
                      'historical_context':'source expression; no Wikidata identity asserted','resolution_status':'REVIEWER_ACCEPTED_SOURCE_NATIVE'},
            'evidence_reference_ids':sorted(refs),'fact_review_ids':[r['review_id'] for r in fact_reviews],
            'chain_review_id':cr['review_id'],'gold_eligible':True,'released':False})
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--history');p.add_argument('--authorizations',default='configs/reviewers_03g.json');p.add_argument('--output',required=True);p.add_argument('--dry-run',action='store_true');args=p.parse_args()
    claims=load_jsonl('data/candidates/source_first_facts.jsonl');chains=load_jsonl('data/candidates/source_first_chains.jsonl'); history_path=discover_history(args.history); history=load_jsonl(history_path) if history_path else []
    config=json.loads(Path(args.authorizations).read_text(encoding='utf-8-sig'));items=config.get('authorized_reviewers',[])
    if not isinstance(items,list) or any(not isinstance(x,dict) or not x.get('reviewer_id') or not x.get('authorization_note') for x in items):raise ValueError('invalid authorization configuration')
    authorized={x['reviewer_id'] for x in items if x.get('active') is True}
    results=derive(claims,chains,history,authorized,archive_checks(claims))
    target=Path(args.output)
    if not target.resolve().is_relative_to(Path('data/candidates').resolve()):raise ValueError('output must be inside data/candidates')
    if not args.dry_run:
        with target.open('x',encoding='utf8',newline='\n') as f:
            for row in results:f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({'gold_eligible':len(results),'released':0,'mode':'dry-run' if args.dry_run else 'created','output':str(target)},ensure_ascii=True))


if __name__=='__main__':main()
