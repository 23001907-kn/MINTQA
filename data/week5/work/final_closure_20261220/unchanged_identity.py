import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');by={x['fact_id']:x for x in facts};state={x['fact_id']:x for x in rd(p/'work/intensive_20261220/fact_identity_all.jsonl')};ann=json.loads((p/'work/intensive_20261220/nso_annex_parsed.json').read_text(encoding='utf8'))['records'];provinces=collections.defaultdict(set)
for fid,s in state.items():
 if fid not in by: continue
 x=by[fid]
 if s['object_global_id'] and x['relation']=='thu\u1ed9c c\u1ea5p t\u1ec9nh':provinces[x['object'].casefold()].add(s['object_global_id'])
items=[('S1-1659-UPD-TAMHAI-PARENT','20992'),('S1-1659-UPD-TANHIEP-PARENT','20434'),('S1-1680-UPD-TANTHANH-PARENT','18919'),('S1-1683-UPD-SANGMOC-PARENT','05719'),('S1-1683-UPD-THUONGQUAN-PARENT','01957'),('S1-1665-UPD-SONKIM1-PARENT','18196'),('S1-1665-UPD-SONKIM2-PARENT','18199'),('S1-1677-UPD-DAKLONG-PARENT','23368'),('S1-1677-UPD-BAXA-PARENT','21538'),('S1-1677-UPD-ROKOI-PARENT','23530'),('S1-1677-UPD-MORAI-PARENT','23536'),('S1-1677-UPD-IADAL-PARENT','23535')];out=[]
for f in facts:
 if f['fact_id'].startswith(('S1-1678-UPD-','S1-1673-UPD-','S1-1660-UPD-','S1-1671-UPD-','S1-1662-UPD-','S1-1687-UPD-','S1-1686-UPD-','S1-1668-UPD-','S1-1664-UPD-','S1-1685-UPD-')):
  name=f['subject'].split(' (')[0].casefold()
  province={'1678':'ngh\u1ec7 an','1673':'l\u00e0o cai','1660':'\u0111\u1eafk l\u1eafk','1671':'l\u00e2m \u0111\u1ed3ng','1662':'\u0111\u1ed3ng nai','1687':'v\u0129nh long','1686':'thanh h\u00f3a','1668':'c\u1ea7n th\u01a1','1664':'gia lai','1685':'h\u1ed3 ch\u00ed minh'}[f['fact_id'].split('-')[1]]
  matches=[x for x in ann if x['province']==province and x['official_name'].casefold()==name]
  if f['fact_id']=='S1-1662-UPD-DAKO-PARENT': matches=[x for x in ann if x['administrative_code']=='25225']  # legal text uses Dak with breve; NSO uses breve+acute
  assert len(matches)==1; items.append((f['fact_id'],matches[0]['administrative_code']))
for fid,code in items:
 f=by[fid];official=next(x for x in ann if x['administrative_code']==code);provs=provinces[f['object'].casefold()];assert len(provs)==1 and (official['official_name'].casefold() in f['subject'].casefold() or fid=='S1-1662-UPD-DAKO-PARENT');out.append({'fact_id':fid,'subject_id':'VN-UNCHANGED-2025-'+code,'object_id':next(iter(provs)),'code_2025':code,'official_name':official['official_name'],'nso_line':official['line'],'source':'https://www.nso.gov.vn/wp-content/uploads/2025/07/19_2025_qd-ttg_30062025-signed-6-143-da-nen.pdf','scope':'unchanged commune and 2025 direct province parent; historical and legal evidence in NQ-specific evidence files','qid_status':'NOT_ASSESSED'})
(w/'unchanged_identity.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('both endpoint local event',len(out))
