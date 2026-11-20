"""Bounded deterministic candidate chain traversal; never certifies evidence."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import time
import tracemalloc
from uuid import uuid4

from src.build_graph import FactGraph
from src.chain_temporal import assess
from src.chain_validation import validate_path
from src.io_utils import read_csv,write_jsonl
from src.schemas import FactChain,KnowledgeFact


def chain_id(facts):
    payload=json.dumps([f.fact_id for f in facts],ensure_ascii=False,separators=(',',':'))
    return 'chain_'+hashlib.sha256(payload.encode()).hexdigest()


def make_chain(path, graph, source_run):
    last=path[-1]
    nodes=[path[0].subject_id]+[f.object_id if f.object_id else f.object_vi for f in path]
    conflicts=[f.fact_id for f in path if f.temporal_class=='CONFLICTED']
    temporal=assess(path)
    shortcut=len(path)>1 and graph.shortcut(nodes[0],last.object_id)
    return FactChain(chain_id=chain_id(path),num_hops=len(path),fact_ids=[f.fact_id for f in path],
        entity_path=nodes,relation_path=[f.relation_id for f in path],start_entity_id=nodes[0],
        answer_entity_id=last.object_id,answer_literal=None if last.object_id else {'value':last.original_object_value,'datatype':last.object_datatype,'display':last.object_vi},
        validation_status='valid',structural_status='VALID',structural_shortcut=shortcut,
        semantic_shortcut_status='UNKNOWN' if shortcut else 'NOT_EVALUATED',
        domain_labels=sorted({f.domain for f in path if f.domain}),temporal_compatibility=temporal,
        fact_review_statuses=['PENDING_REVIEW']*len(path),evidence_statuses=[f.evidence_status for f in path],
        conflicting_fact_ids=conflicts,review_status='CONFLICTED' if conflicts else 'NEEDS_TEMPORAL_CONTEXT',
        qa_eligible=False,source_run_id=source_run)


def generate(graph,source_run,max_per_hop=500,max_expansions_per_start=1000,max_per_pattern=40, allowed_domains=None):
    accepted=[]; counts=Counter(); patterns=Counter(); rejected=Counter(); flagged=[]; attempts=Counter(); expansions=0
    for start in sorted(graph.out):
        per_start=0
        def traverse(path):
            nonlocal per_start,expansions
            node=path[-1].object_id if path else start
            if node is None or len(path)>=4: return
            for fact in graph.out.get(node,[]):
                if per_start>=max_expansions_per_start:
                    rejected['expansion_limit']+=1; return
                per_start+=1; expansions+=1
                candidate=path+[fact]; hop=len(candidate); attempts[str(hop)]+=1
                reason=validate_path(candidate)
                if reason:
                    rejected[reason]+=1
                    flagged.append({'fact_ids':[f.fact_id for f in candidate],'reason':reason})
                    continue
                if allowed_domains and any(f.domain not in allowed_domains for f in candidate):
                    rejected['domain_filter']+=1
                    flagged.append({'fact_ids':[f.fact_id for f in candidate],'reason':'domain_filter'}); continue
                chain=make_chain(candidate,graph,source_run)
                pattern=' > '.join(chain.relation_path)
                if chain.temporal_compatibility=='INCOMPATIBLE':
                    rejected['temporal_incompatible']+=1
                    flagged.append({'fact_ids':chain.fact_ids,'reason':'temporal_incompatible'}); continue
                if counts[str(hop)]>=max_per_hop:
                    rejected['hop_limit']+=1
                    flagged.append({'fact_ids':chain.fact_ids,'reason':'hop_limit'})
                elif patterns[pattern]>=max_per_pattern:
                    rejected['pattern_limit']+=1
                    flagged.append({'fact_ids':chain.fact_ids,'reason':'pattern_limit'})
                else:
                    accepted.append(chain); counts[str(hop)]+=1; patterns[pattern]+=1
                    if chain.structural_shortcut:
                        flagged.append({'fact_ids':chain.fact_ids,'reason':'structural_shortcut_semantic_unknown'})
                traverse(candidate)
        traverse([])
    metrics={'bounded_attempts_by_hop':dict(attempts),'accepted_by_hop':dict(counts),'pattern_counts':dict(patterns),
             'rejected_counts':dict(rejected),'graph_expansions':expansions,
             'limits':{'max_per_hop':max_per_hop,'max_per_pattern':max_per_pattern,'max_expansions_per_start':max_expansions_per_start}}
    return accepted,metrics,flagged


def count_all_structural(graph, max_expansions=2000000):
    """Count all simple directed fact paths up to four hops without sampling."""
    counts=Counter()
    expansions=0
    def walk(start,path):
        nonlocal expansions
        if len(path)==4: return
        node=path[-1].object_id if path else start
        if node is None: return
        for fact in graph.out.get(node,[]):
            expansions += 1
            if expansions > max_expansions:
                raise RuntimeError("full structural count exceeds safety bound")
            candidate=path+[fact]
            if validate_path(candidate): continue
            counts[str(len(candidate))]+=1
            walk(start,candidate)
    for start in sorted(graph.out): walk(start,[])
    return dict(counts)


def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='data/processed/runs/20261119T100153-03bc7f32/facts.csv');
    p.add_argument('--max-per-hop',type=int,default=500); p.add_argument('--max-per-pattern',type=int,default=40)
    p.add_argument('--max-expansions-per-start',type=int,default=1000); p.add_argument('--seed',type=int,default=42)
    p.add_argument('--allowed-domains',nargs='*'); p.add_argument('--run-only',action='store_true'); args=p.parse_args()
    if min(args.max_per_hop,args.max_per_pattern,args.max_expansions_per_start)<1: p.error('limits must be positive')
    destinations=[Path('data/candidates/chain_candidates.jsonl'),Path('data/processed/chain_stats.json'),Path('data/processed/chain_rejections.json')]
    if not args.run_only and any(p.exists() for p in destinations):
        raise FileExistsError('candidate output already exists; refusing to overwrite')
    start=time.perf_counter(); tracemalloc.start()
    facts=read_csv(args.input,KnowledgeFact); graph=FactGraph(facts)
    source_run=Path(args.input).parent.name
    chains,stats,flags=generate(graph,source_run,args.max_per_hop,args.max_expansions_per_start,args.max_per_pattern,set(args.allowed_domains or []))
    full_counts=count_all_structural(graph)
    elapsed=time.perf_counter()-start; _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    domains=Counter(d for c in chains for d in c.domain_labels)
    stats.update({'complete_structurally_valid_paths_before_sampling':full_counts,'facts_loaded':len(facts),'graph_entity_nodes':len(graph.nodes),'graph_edges':len(graph.facts),
       'entity_edges':sum(f.object_id is not None for f in facts),'literal_edges':sum(f.object_id is None for f in facts),
       'accepted_total':len(chains),'structural_shortcuts':sum(c.structural_shortcut for c in chains),
       'temporal_counts':dict(Counter(c.temporal_compatibility for c in chains)),
       'review_counts':dict(Counter(c.review_status for c in chains)),
       'human_verified':0,'qa_eligible':sum(c.qa_eligible for c in chains),
       'domain_counts_nonexclusive':dict(domains),'cross_domain':sum(len(c.domain_labels)>1 for c in chains),
       'unique_patterns':len(stats['pattern_counts']),'unique_start_entities':len({c.start_entity_id for c in chains}),
       'unique_answer_entities':len({c.answer_entity_id for c in chains if c.answer_entity_id}),
       'administrative_only':sum(all(p in {'P17','P131','P150','P36'} for p in c.relation_path) for c in chains),
       'runtime_seconds':elapsed,'peak_python_tracemalloc_bytes':peak,'chains_per_second':len(chains)/elapsed if elapsed else None,
       'python':platform.python_version(),'seed':args.seed,'seed_note':'Traversal is sorted and deterministic; seed reserved, no random sampling.',
       'input_sha256':hashlib.sha256(Path(args.input).read_bytes()).hexdigest(),
       'warning':'Counts are bounded traversal observations, not complete unsampled path counts.'})
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03a-'+uuid4().hex[:8]
    directory=Path('data/candidates/runs')/runid; directory.mkdir(parents=True,exist_ok=False)
    write_jsonl(directory/'chain_candidates.jsonl',chains)
    (directory/'chain_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
    (directory/'chain_rejections.json').write_text(json.dumps({'counts':stats['rejected_counts'],'flagged':flags},ensure_ascii=False,indent=2),encoding='utf8')
    config={k:v for k,v in vars(args).items()}; config_bytes=json.dumps(config,sort_keys=True).encode()
    (directory/'manifest.json').write_text(json.dumps({'run_id':runid,'input_sha256':stats['input_sha256'],
        'config':config,'config_sha256':hashlib.sha256(config_bytes).hexdigest(),'completed_at':datetime.now(timezone.utc).isoformat(),
        'warning':'unverified candidates, not QA eligible'},indent=2),encoding='utf8')
    # Public copies are create-only to avoid clobbering previous results.
    for src,dst in ([] if args.run_only else [(directory/'chain_candidates.jsonl',Path('data/candidates/chain_candidates.jsonl')),
                    (directory/'chain_stats.json',Path('data/processed/chain_stats.json')),
                    (directory/'chain_rejections.json',Path('data/processed/chain_rejections.json'))]):
        with dst.open('xb') as out: out.write(src.read_bytes())
    print(json.dumps({'run_directory':str(directory),**stats},ensure_ascii=False,indent=2))


if __name__=='__main__': main()
