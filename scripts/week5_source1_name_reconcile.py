"""Reconcile all machine-flagged names without asserting equivalence of legal entities."""
import pathlib,json,re,collections,unicodedata
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2'); B=pathlib.Path('data/week5/runs/week5_completion_20261213')
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
rows=read(P/'experimental_parser_queue.jsonl'); facts=read(B/'candidate_facts.jsonl');byid={x['fact_id']:x for x in facts}
gaz={(x['resolution'],x['clause']):x for x in read(P/'gazette_clause_comparison_v3.jsonl') if x['status']!='EXTRA_OFFICIAL_CLAUSE'}
def key(s):
 s=unicodedata.normalize('NFC',s).casefold();s=re.sub(r'\s*\([^)]*\)','',s);return ' '.join(s.split())
out=[];counts=collections.Counter()
for r in rows:
 for p in r['potential_missing_name']:
  prior=[byid[x] for x in r['existing_fact_ids'] if x in byid];same=[x for x in prior if key(x.get('object',''))==key(p['object'])]
  category='SOURCE_CONFLICT_QUARANTINE' if r['status']=='CONFLICT_QUARANTINE' else 'SAME_NAME_QUALIFIER_REVIEW' if same else 'NO_NAME_MATCH_WITHIN_LINKED_CLAUSE'
  g=gaz[(r['resolution'],r['clause'])]
  out.append({'resolution':r['resolution'],'clause':r['clause'],'subject_candidate':g['subject_candidate'],'object_candidate':p['object'],'scope_candidate':p['scope'],'status':category,'same_base_name_fact_ids':[x['fact_id'] for x in same],'official_gazette_file':g['official_gazette_file'],'official_gazette_pdf_sha256':g['official_gazette_pdf_sha256'],'official_clause_text':g['official_clause_text'],'caveat':'Name similarity is only a review signal; linked existing IDs may be incomplete. Do not count as new or duplicate without legal identity and provenance verification.'});counts[category]+=1
assert len(out)==1622,(len(out),dict(counts))
(P/'potential_missing_names_reconciled.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(json.dumps(dict(counts),ensure_ascii=False))