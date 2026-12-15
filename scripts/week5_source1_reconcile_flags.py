"""Reconcile the 1,622 legacy parser flags with the current attributed candidates."""
import pathlib,json,re,collections,hashlib,unicodedata
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
flags=read('potential_missing_names_reconciled.jsonl');facts=read('working_candidate_facts.jsonl');assert len(flags)==1622
by=collections.defaultdict(list)
for f in facts:
 if str(f.get('source_id'))!='1' or f.get('relation')!='hình thành từ':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',f['fact_id'],re.I)
 if m:by[(m[1],int(m[2]))].append(f)
def norm(s):return ' '.join(re.sub(r'\s*\(', ' (', unicodedata.normalize('NFC',s or '')).casefold().split())
def clean(s):return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s or '',flags=re.I))
def unqual(s):return norm(re.sub(r'\s*\([^)]*\)','',clean(s)))
counts=collections.Counter();results=[]
for x in flags:
 name=clean(x['object_candidate']);pool=by[(x['resolution'],int(x['clause']))];exact=[r['fact_id'] for r in pool if clean(r.get('object'))==name]
 loose=[r['fact_id'] for r in pool if unqual(r.get('object'))==unqual(name)]
 if exact:status='TEXT_MATCH_IN_CURRENT_CLAUSE_IDENTITY_PENDING';matches=exact
 elif loose:
  if x['resolution']=='1655' and int(x['clause']) in (62,63):status='LOCALITY_CORROBORATED_OFFICIAL';matches=loose
  else:status='QUALIFIER_DIFFERENCE_IDENTITY_PENDING';matches=loose
 elif x['resolution']=='1687' and int(x['clause'])==59 and re.search(r'v\u00e0c\u00e1c|v\u00e0x\u00e3|v\u00e0ph\u01b0\u1eddng',name):
  wanted={'S1-1687-059-origin-1','S1-1687-059-origin-tan-thach-signed'}
  hits=[r for r in pool if r['fact_id'] in wanted]
  expected={norm('th\u1ecb tr\u1ea5n Ch\u00e2u Th\u00e0nh (huy\u1ec7n Ch\u00e2u Th\u00e0nh, t\u1ec9nh B\u1ebfn Tre)'),norm('x\u00e3 T\u00e2n Th\u1ea1ch')}
  if len(hits)==2 and {clean(r.get('object')) for r in hits}==expected:
   status='JOINED_FLAG_ALREADY_SPLIT_IDENTITY_PENDING';matches=sorted(wanted)
  else:status='PARSER_JOINED_NAMES_REVIEW';matches=[]
 else:status='NO_MATCH_IN_LINKED_CLAUSE_REVIEW';matches=[]
 counts[status]+=1
 results.append({'resolution':x['resolution'],'clause':x['clause'],'object_candidate':x['object_candidate'],'status':status,'matching_ids':matches,'identity_evidence_urls':(['https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-so-1655-nq-ubtvqh15-sap-xep-cac-dvhc-cap-xa-cua-tinh-ca-mau-nam-2025-11925061619471695.htm','https://xaydungchinhsach.chinhphu.vn/du-kien-ten-goi-cac-xa-phuong-cua-tinh-ca-mau-moi-sau-sap-xep-hop-nhat-119250519113806092.htm','https://files-vnportalcmu.camau.gov.vn/cmu-chinhquyen/2728/tintuc/2025/5/signed-signed-phe%20duyet%20dieu%20chinh%20dong%20nam.638840208098007089.pdf'] if status=='LOCALITY_CORROBORATED_OFFICIAL' else []),'gazette_pdf':x['official_gazette_file'],'caveat':'Text match does not verify entity identity, semantics, Wikidata or cross-source dedup; unmatched names may have alternative ID or parser errors.'})
out=P/'legacy_1622_reconciled_current.jsonl';out.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in results),encoding='utf8')
print(json.dumps({'count':len(results),'categories':dict(counts),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},ensure_ascii=False))