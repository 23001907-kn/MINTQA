"""Safe CSV review validation and immutable history snapshots; no auto-approvals."""
import argparse,csv,json,sys
from pathlib import Path
from src.review_import import validate_record,append_new_history,source_claim_evidence_catalog


def load_jsonl(path):
    with Path(path).open(encoding='utf8') as f:return [json.loads(line) for line in f if line.strip()]


def read_decisions(path,target_type):
    records=[]
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            fields=('review_id','reviewer_id','decision','reviewed_at','evidence_reference_ids','rationale','review_version')
            if not any((row.get(k) or '').strip() for k in fields):continue
            try: refs=json.loads(row.get('evidence_reference_ids') or '[]')
            except json.JSONDecodeError as e:raise ValueError('evidence_reference_ids must be a JSON list') from e
            record={k:(row.get(k) or '').strip() for k in ('review_id','reviewer_id','decision','reviewed_at','rationale','review_version')}
            if not isinstance(refs,list) or not refs: raise ValueError('a decision requires at least one evidence reference')
            record['target_type']=target_type;record[target_type+'_id']=(row.get('target_id') or '').strip();record['source_reference_ids']=refs
            record['supersedes_review_id']=(row.get('supersedes_review_id') or '').strip()
            if target_type=='chain':
                for key in ('semantic_approval','historical_accepted','answer_identity_accepted','conflict_resolved','temporal_accepted','answer_unambiguous'):
                    record[key]=(row.get(key) or '').strip().lower()=='true'
            records.append(record)
    return records


def validate_batch(records,facts,chains,evidence,history):
    checked=[]
    for record in list(history)+list(records):
        target=record.get(record['target_type']+'_id')
        previous=[x for x in checked if x['target_type']==record['target_type'] and x.get(record['target_type']+'_id')==target]
        if previous and previous[-1]['decision'] != record['decision'] and record.get('supersedes_review_id') != previous[-1]['review_id']:
            raise ValueError('conflicting decision must explicitly supersede latest review')
        validate_record(record,facts,chains,evidence,checked);checked.append(record)
    return checked


def discover_history(explicit=None):
    if explicit: return Path(explicit)
    candidates=sorted(Path('data/review').glob('phase03f_history*.jsonl'))
    if len(candidates)>1: raise ValueError('multiple history snapshots; specify --history explicitly')
    return candidates[0] if candidates else None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--facts-csv',default='data/review/phase03f_fact_decisions.csv');p.add_argument('--chains-csv',default='data/review/phase03f_chain_decisions.csv')
    p.add_argument('--history');p.add_argument('--output-history');p.add_argument('--commit',action='store_true');args=p.parse_args()
    claims=load_jsonl('data/candidates/source_first_facts.jsonl');cs=load_jsonl('data/candidates/source_first_chains.jsonl')
    facts={x['source_claim_id']:x for x in claims};chains={x['chain_id']:x for x in cs}; evidence=source_claim_evidence_catalog(claims)
    history_path=discover_history(args.history)
    history=load_jsonl(history_path) if history_path else []
    records=read_decisions(args.facts_csv,'fact')+read_decisions(args.chains_csv,'chain')
    validate_batch(records,facts,chains,evidence,history)
    if args.commit:
        if not records:raise ValueError('no human decisions to import')
        if not args.output_history:raise ValueError('--output-history is required for commit')
        out=Path(args.output_history)
        if out.parent.resolve()!=Path('data/review').resolve() or not out.name.startswith('phase03f_history') or out.suffix!='.jsonl':raise ValueError('output must be data/review/phase03f_history*.jsonl')
        append_new_history(out,records,facts,chains,evidence,history)
    print(json.dumps({'mode':'commit' if args.commit else 'dry-run','pending_skipped':True,'validated_new_decisions':len(records),'history_records':len(history),'gold_release_enabled':False}))


if __name__=='__main__':main()
