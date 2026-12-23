import json,re,pathlib,unicodedata,collections
p=pathlib.Path('data/week5'); w=p/'work/bulk_20261220'; d=p/'delivery_current';
rows=[json.loads(x) for x in (d/'candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]; audit=[json.loads(x) for x in (p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl').read_text(encoding='utf8').splitlines() if json.loads(x)['resolution']=='1657']; byid={x['fact_id']:x for x in rows};
def normal(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s).casefold().replace('**','')).strip()
def entity(s): return normal(re.sub(r' \(.*','',s)).replace('thị trấn ','').replace('phường ','').replace('xã ','')
lines=(w/'cao_bang_text_a.txt').read_text(encoding='utf8').splitlines()+(w/'cao_bang_text_b.txt').read_text(encoding='utf8').splitlines()+(w/'cao_bang_text_c.txt').read_text(encoding='utf8').splitlines(); proposals=[]
for line in lines:
 line=re.sub(r'^L\d+:\s*','',line).replace('**','')
 m=re.search(r'\bThành lập\s+(xã|phường)\s+(.+?)\s+trên cơ sở.+?ĐVHC:\s*(.+?)(?:,\s*[nN]ơi đặt|,\s*Nơi đặt|,\s*trụ sở)',line,flags=re.I)
 if not m:continue
 districts=re.findall(r'\(huyện\s+([^()]+)\)',m.group(3),flags=re.I)
 if len(districts)!=1 or re.search(r'\((?:thành phố|thị xã)\s+',m.group(3),flags=re.I):continue
 proposals.append({'subject':normal(m.group(1)+' '+m.group(2)),'component_text':m.group(3),'district':districts[0],'quote':line})
existing={x['fact_id']:x for x in json.loads((p/'work/recovery_20261220/nq1657_identity_evidence.json').read_text(encoding='utf8'))}; existing.update({x['fact_id']:x for x in json.loads((w/'resolved_identity.json').read_text(encoding='utf8'))}); mapped={x['fact_id']:x for x in map(json.loads,(p/'work/sprint07_20261218/subject_fact_mapping.jsonl').read_text(encoding='utf8').splitlines())}; found=[]; rejected=[]
for a in audit:
 if a['clause']<=9:continue
 matches=[z for z in proposals if z['subject']==normal(re.sub(r' \(.*','',a['subject']))]
 if not matches: rejected.append((a['clause'],'no_proposal'));continue
 signatures={(x['district'],normal(x['component_text'])) for x in matches}
 if len(signatures)!=1: rejected.append((a['clause'],'conflicting_proposals'));continue
 z=matches[0]; ids=a['origin_ids']; candidates=[byid[x] for x in ids]
 if a['status']!='NAME_COUNT_MATCH' or len(candidates)!=a['expected_count']: rejected.append((a['clause'],'audit_mismatch'));continue
 number=re.search(r'nhập (?:nguyên trạng )?(\d+) ĐVHC',z['quote'],flags=re.I)
 if not number or int(number.group(1))!=len(candidates): rejected.append((a['clause'],'proposal_count_mismatch'));continue
 text=normal(z['component_text']); match=[]
 for c in candidates:
  old=entity(c['object']); match.append(bool(re.search(r'(?<!\w)'+re.escape(old)+r'(?!\w)',text)))
 if not all(match): rejected.append((a['clause'],'name_mismatch'));continue
 for c in candidates:
  if c['fact_id'] in existing: continue
  old=c['object']; name=re.sub(r' \(trước sắp xếp; cần định danh\)$','',old); name=re.sub(r' \(huyện [^)]+\)$','',name)
  if name==old: rejected.append((a['clause'],'unexpected_object'));break
  found.append({'fact_id':c['fact_id'],'clause':a['clause'],'subject_internal_id':mapped[c['fact_id']]['subject_internal_id'],'old_object':old,'new_object':f"{name} (huyện {z['district']}, tỉnh Cao Bằng; trước sắp xếp)",'district_before':z['district'],'proposal_quote':z['quote'],'status':'RESOLVED_WITH_CONTEXT','source_url':'https://hdndcaobang.gov.vn/uploads/ky-yeu-sach-dien-tu/1189-to-trinh-va-du-thao-nghi-quyet-ve-chu-truong-sap-nhap-don-vi-hanh-chinh-cap-xa_.pdf','resolution':'1657/NQ-UBTVQH15','qid_verified':None})
for i,x in enumerate(sorted(found,key=lambda x:x['fact_id']),1):x['object_internal_id']=f'VN-NEW-{3100104+i}'
assert len({x['fact_id'] for x in found})==len(found)
(w/'bulk_preview2.json').write_text(json.dumps({'found':found,'rejected':rejected},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'proposals':len(proposals),'found':len(found),'clauses':len(set(x['clause'] for x in found)),'rejected':rejected},ensure_ascii=False))

