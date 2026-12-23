"""Summarize provisional week-5 candidate facts and popularity data; generate/check report."""
import collections,json,pathlib,math,sys,subprocess,re
from scipy.stats import spearmanr
P=pathlib.Path(__file__).resolve().parent
WEEK5=next(x for x in P.parents if (x/'runs'/'week5_completion_20261213').is_dir())
FIELDS=['fact_id','source_id','domain','relation','label','subject','subject_qid','object','object_qid','old_value','effective_date','passed_date','doc_url','intermediate_values','quote','access_date','label_source','in_sample','check_result','fail_reason']
KEYS=['fact_pop_near_T1','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']
def read(path):
 with path.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def matrix(rows):
 rows=[x for x in rows if x.get('vi_views_12_months') is True];out={}
 for a in KEYS:
  out[a]={}
  for b in KEYS:
   pairs=[(x.get(a),x.get(b)) for x in rows if isinstance(x.get(a),(int,float)) and isinstance(x.get(b),(int,float)) and not isinstance(x.get(a),bool) and not isinstance(x.get(b),bool)]
   rho=None
   if len(pairs)>=3 and len({x for x,y in pairs})>1 and len({y for x,y in pairs})>1:
    rho=float(spearmanr([x for x,y in pairs],[y for x,y in pairs]).statistic)
    if not math.isfinite(rho):rho=None
   out[a][b]={'rho':rho,'n':len(pairs)}
 return out
def calculate():
 audit_1655=read(WEEK5/'work'/'closure_20261216'/'nq1655_clause_comparison.jsonl')
 decision_1655=json.loads((WEEK5/'work'/'final_execution_20261217'/'nq1655_extraction_decision.json').read_text(encoding='utf8'))
 decision_1670=json.loads((WEEK5/'work'/'completion_sprint_20261217'/'nq1670_extraction_decision.json').read_text(encoding='utf8'))
 decision_1657=json.loads((WEEK5/'work'/'completion_sprint_20261217'/'nq1657_extraction_decision.json').read_text(encoding='utf8'))
 decision_1661=json.loads((WEEK5/'work'/'sprint02_20261217'/'nq1661_extraction_decision.json').read_text(encoding='utf8'))
 decision_1675=json.loads((WEEK5/'work'/'sprint02_20261217'/'nq1675_extraction_decision.json').read_text(encoding='utf8'))
 decision_1658=json.loads((WEEK5/'work'/'sprint05_20261218'/'nq1658_extraction_decision.json').read_text(encoding='utf8'))
 decision_1681=json.loads((WEEK5/'work'/'sprint05_20261218'/'nq1681_extraction_decision.json').read_text(encoding='utf8'))
 decision_1654=json.loads((WEEK5/'work'/'sprint05_20261218'/'nq1654_extraction_decision.json').read_text(encoding='utf8'))
 decision_1684=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1684_extraction_decision.json').read_text(encoding='utf8'))
 decision_1663=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1663_extraction_decision.json').read_text(encoding='utf8'))
 decision_1666=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1666_extraction_decision.json').read_text(encoding='utf8'))
 decision_1682=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1682_extraction_decision.json').read_text(encoding='utf8'))
 decision_1672=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1672_extraction_decision.json').read_text(encoding='utf8'))
 decision_1674=json.loads((WEEK5/'work'/'sprint06_20261218'/'nq1674_extraction_decision.json').read_text(encoding='utf8'))
 decision_1676=json.loads((WEEK5/'work'/'sprint07_20261218'/'nq1676_extraction_decision.json').read_text(encoding='utf8'))
 decision_1669=json.loads((WEEK5/'work'/'sprint07_20261218'/'nq1669_extraction_decision.json').read_text(encoding='utf8'))
 decision_1659=json.loads((WEEK5/'work'/'intensive_20261220'/'nq1659_extraction_decision.json').read_text(encoding='utf8'))
 decision_1667=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1667_extraction_decision.json').read_text(encoding='utf8'))
 decision_1680=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1680_extraction_decision.json').read_text(encoding='utf8'))
 decision_1683=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1683_extraction_decision.json').read_text(encoding='utf8'))
 decision_1665=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1665_extraction_decision.json').read_text(encoding='utf8'))
 decision_1677=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1677_extraction_decision.json').read_text(encoding='utf8'))
 decision_1678=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1678_extraction_decision.json').read_text(encoding='utf8'))
 decision_1673=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1673_extraction_decision.json').read_text(encoding='utf8'))
 decision_1662=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1662_extraction_decision.json').read_text(encoding='utf8'))
 decision_1687=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1687_extraction_decision.json').read_text(encoding='utf8'))
 decision_1686=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1686_extraction_decision.json').read_text(encoding='utf8'))
 decision_1668=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1668_extraction_decision.json').read_text(encoding='utf8'))
 decision_1664=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1664_extraction_decision.json').read_text(encoding='utf8'))
 decision_1685=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1685_extraction_decision.json').read_text(encoding='utf8'))
 decision_1656=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1656_extraction_decision.json').read_text(encoding='utf8'))
 decision_1660=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1660_extraction_decision.json').read_text(encoding='utf8'))
 decision_1671=json.loads((WEEK5/'work'/'final_closure_20261220'/'nq1671_extraction_decision.json').read_text(encoding='utf8'))
 decisions=(decision_1660,decision_1671,decision_1656,decision_1685,decision_1664,decision_1668,decision_1686,decision_1687,decision_1662,decision_1673,decision_1678,decision_1677,decision_1665,decision_1683,decision_1680,decision_1667,decision_1659,decision_1655,decision_1670,decision_1657,decision_1661,decision_1675,decision_1658,decision_1681,decision_1654,decision_1684,decision_1663,decision_1666,decision_1682,decision_1672,decision_1674,decision_1676,decision_1669)
 scoped_raw_total=sum(d['coverage']['raw_extracted_triples'] for d in decisions)
 scoped_prior=json.loads((WEEK5/'work'/'sprint06_20261218'/'scoped_source1_metrics.json').read_text(encoding='utf8'))['resolutions']
 scoped_raw_updated=sum(d['raw_updated'] for d in scoped_prior)+decision_1676['coverage']['updated_parent_relations']+decision_1669['coverage']['updated_parent_relations']+decision_1659['coverage']['updated_parent_relations']+decision_1680['coverage']['updated_parent_relations']+decision_1683['coverage']['updated_parent_relations']+decision_1665['coverage']['updated_parent_relations']+decision_1677['coverage']['updated_parent_relations']+decision_1678['coverage']['updated_parent_relations']+decision_1673['coverage']['updated_parent_relations']+decision_1662['coverage']['updated_parent_relations']+decision_1687['coverage']['updated_parent_relations']+decision_1686['coverage']['updated_parent_relations']+decision_1668['coverage']['updated_parent_relations']+decision_1664['coverage']['updated_parent_relations']+decision_1685['coverage']['updated_parent_relations']+decision_1660['coverage']['updated_parent_relations']+decision_1671['coverage']['updated_parent_relations']
 source5_matrix=read(WEEK5/'work'/'sprint02_20261217'/'source5_reconciled.jsonl')
 for entry in source5_matrix:
  if entry['province']=='tỉnh Lạng Sơn' and entry['office']=='chủ tịch UBND':
   entry['status']='UPDATED_CANDIDATE'  # See final closure evidence; not a C1-C5 verdict.
 hanoi_ev=json.loads((WEEK5/'work'/'final_execution_20261217'/'hanoi_chair_decision_evidence.json').read_text(encoding='utf8'))
 fallback=json.loads((WEEK5/'work'/'sprint06_20261218'/'fallback_popularity_metrics.json').read_text(encoding='utf8'))
 facts=read(P/'candidate_facts_20_fields.jsonl');pop=read(P/'popularity_results.jsonl');historic=read(WEEK5/'work'/'task2_deep_batch_20261213'/'sample_reviews_updated.jsonl');coverage=json.loads((WEEK5/'runs'/'week5_completion_20261213'/'source1_resolution_coverage.json').read_text(encoding='utf8'))
 assert all(set(x)==set(FIELDS) for x in facts) and len({x['fact_id'] for x in facts})==len(facts)
 assert all(x['label'] in ('New','Updated','KG-new') and x['in_sample'] is False for x in facts)
 assert len(pop)==1000 and sum(x.get('property_id') in ('P17','P27','P495') for x in pop)<=200
 rows=[]
 for src in map(str,range(1,8)):
  for lab in ('New','Updated','KG-new'):
   group=[x for x in facts if src in str(x['source_id']).split('|') and x['label']==lab]
   if not group:continue
   rows.append({'source':src,'label':lab,'candidate_ids':len(group),'date_field_present':sum(bool(x.get('effective_date')) for x in group),'raw':(scoped_raw_total-scoped_raw_updated if lab=='New' else scoped_raw_updated) if src=='1' and lab in ('New','Updated') else None,'raw_scope':f'{len(decisions)} completed resolutions only' if src=='1' else None,'semantic_unique':None,'verified_both_qid':None,'verified_effective_dates':None,'events':None})
 for row in rows:
  if row['source']=='2' and row['label']=='New':
   row.update(raw=52,raw_scope='provincial formation relations only',semantic_unique=52,events=23)
  if row['source']=='3' and row['label']=='New':
   row.update(raw=2,raw_scope='agriculture and environment ministry formation only',semantic_unique=2,verified_effective_dates=2,events=1)
  if row['source']=='4' and row['label']=='Updated':
   row.update(raw=1,raw_scope='Foreign Ministry reviewed change only',semantic_unique=1,events=1)
  if row['source']=='5' and row['label']=='Updated':
   row.update(raw=1,raw_scope='Lang Son chairperson reviewed only',semantic_unique=1,verified_effective_dates=3,events=1)
 hist={}
 for s in map(str,range(1,8)):
  x=[r for r in historic if str(r.get('source_id'))==s];c=collections.Counter(r.get('verdict') for r in x)
  hist[s]={'n':len(x),'pass':c['PASS'],'fail':c['FAIL'],'unverified':c['UNVERIFIED'],'official_sample':False,'rate':None,'wilson95':None,'projected_yield':None}
 cov={k:sum(x.get(k) is not None for x in pop) for k in ['fact_pop_near_T1','fact_pop_2026','F_R','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024']}
 subj={}
 for x in pop:
  q=x.get('subject_qid');v=x.get('bot_stub');
  if q in subj and subj[q]!=v:raise ValueError(('inconsistent bot status',q))
  subj[q]=v
 bot=dict(collections.Counter(subj.values())); types={}
 for x in pop:
  q=x.get('subject_qid');t=x.get('subject_type');v=x.get('bot_stub')
  if q in types and types[q]!=(t,v):raise ValueError(('inconsistent bot subject type',q))
  types[q]=(t,v)
 bytype={}
 for t,v in types.values():
  if t not in bytype:bytype[t]=collections.Counter()
  bytype[t][v]+=1
 bytype={k:dict(v) for k,v in bytype.items()}
 unknown=dict(collections.Counter(k for r in historic for k,v in r['conditions'].items() if v['status']=='UNKNOWN'))
 identity=json.loads((WEEK5/'work'/'final_closure_20261220'/'scoped_identity_summary.json').read_text(encoding='utf8'))
 return {'scoped_identity':identity,'scoped_raw_total':scoped_raw_total,'scoped_raw_updated':scoped_raw_updated,'conditions_unknown':unknown,'resolutions_complete':sum(x['coverage_status']=='COMPLETE' or any(x['resolution']==d['resolution'][:4] and d['extraction_status']=='EXTRACTION_COMPLETE' for d in (decision_1660,decision_1671,decision_1656,decision_1685,decision_1664,decision_1668,decision_1686,decision_1687,decision_1662,decision_1673,decision_1678,decision_1677,decision_1665,decision_1683,decision_1680,decision_1667,decision_1659,decision_1655,decision_1670,decision_1657,decision_1661,decision_1675,decision_1658,decision_1681,decision_1654,decision_1684,decision_1663,decision_1666,decision_1682,decision_1672,decision_1674,decision_1676,decision_1669)) for x in coverage),'resolutions_total':len(coverage),'candidate_ids':len(facts),'both_qid_syntax_present':sum(bool(re.fullmatch(r'Q[1-9][0-9]*',str(x.get('subject_qid'))) and re.fullmatch(r'Q[1-9][0-9]*',str(x.get('object_qid')))) for x in facts),'labels':dict(collections.Counter(x['label'] for x in facts)),'rows':rows,'historical_sample':hist,'popularity':{'facts':len(pop),'restricted':sum(x.get('property_id') in ('P17','P27','P495') for x in pop),'coverage':cov,'subjects':len(subj),'bot':bot,'bot_by_type':bytype,'historical_vs_2026_spearman':fallback['spearman_2022_vs_2026'],'historical_vs_2026_n':fallback['spearman_n']},'matrix_before':matrix(pop),'matrix_excluding_true':matrix([x for x in pop if x.get('bot_stub')!='true']),'source1_1655_scoped':{'clauses':len(audit_1655),'expected_origin_mentions':sum(sum(r.get('expected',{}).values()) for r in audit_1655),'existing_origin_rows':sum(sum(r.get('existing',{}).values()) for r in audit_1655),'raw_triples':decision_1655['coverage']['raw_extracted_triples'],'scope':'NQ 1655 extraction complete; legal identity and benchmark verification remain unresolved'},'source5_verified_date_in_reviewed_scope':sum((r['fact_id']==hanoi_ev['fact_id'] and r['effective_date']==hanoi_ev['decision_date']) or (r['fact_id']=='S5-2025-LAICHAU-CHUTICH' and r['effective_date']=='2025-11-21') or (r['fact_id']=='S5-2025-LANGSON-CHUTICH' and r['effective_date']=='2025-10-24') for r in facts),'source5_endpoint_review':dict(collections.Counter(r['status'] for r in source5_matrix)),'source4_endpoint_review':dict(collections.Counter(r['classification'] for r in read(WEEK5/'work'/'final_execution_20261217'/'source4_t2_reassessment.jsonl'))),'limitations':['Universe incomplete; counts by ID are not semantic dedup.','QID identity, event count, exact fact-effective dates and raw completeness not established.','Historical sample is not a new frozen sample; no source-wide inference.','Unknown bot status is retained after excluding true; effect is not established.']}
def report(z):
 queue=read(WEEK5/'work'/'source1_batch_stage_20261213_v2'/'legacy_1622_reconciled_current.jsonl')
 corroborated=sum(x['status']=='LOCALITY_CORROBORATED_OFFICIAL' for x in queue)
 parents=read(WEEK5/'work'/'source1_batch_stage_20261213_v2'/'parent_34_resolution_reconciliation_20261213_v2.jsonl')
 fixes=read(WEEK5/'work'/'source1_batch_stage_20261213_v2'/'subject_spelling_corrections_20261213.jsonl')
 batch=collections.Counter(x['classification'] for x in read(WEEK5/'work'/'task1_semantic_scan_20261213'/'classifications.jsonl'))
 p=z['popularity'];c=p['coverage'];h=z['historical_sample'];
 a=['MINTQA-VI — TUẦN 5: KẾT QUẢ CHƯA HOÀN TẤT','1. Kiểm kê ứng viên: ID, không phải fact unique đã xác minh','Nguồn   Nhãn         ID    Raw  Unique  QID  Ngày*  Event']
 for r in z['rows']:
  raw='NA' if r['raw'] is None else str(r['raw'])
  unique='NA' if r['semantic_unique'] is None else str(r['semantic_unique'])
  events='NA' if r['events'] is None else str(r['events'])
  exact='NA' if r['verified_effective_dates'] is None else str(r['verified_effective_dates'])
  a.append(f"{r['source']:<7} {r['label']:<10} {r['candidate_ids']:>6} {raw:>6} {unique:>7}   NA {exact:>6} {events:>6}")
 a.append('Nguon 2: 52/52 va 23 event chi tinh quan he hinh thanh.')
 a.append('Nguon 3: 2/2 va 1 event chi bo Nong nghiep va Moi truong.')
 a.append('Nguon 4: 1/1 chi bo Ngoai giao; nguon 5: 1/1 chi Lang Son.')
 a.append('Ngay* nguon 5: 3 ho so da ra; khong phai toan nguon.')
 a.append(f"Raw nguon 1: {z['resolutions_complete']} nghi quyet da kiem ke; chua du toan nguon.")
 a += [f"Tổng ID: {z['candidate_ids']}  |  New: {z['labels'].get('New',0)}  |  Updated: {z['labels'].get('Updated',0)}",'Nguồn 2/5 có ID chung: giữ hai provenance, không cộng số ID theo dòng.','Một ID sai nguồn đã cách ly; không xuất trong bảng ứng viên.',f"{z['both_qid_syntax_present']} ID có hai trường dạng QID; chưa tính là QID xác minh.",'Ngày có trường chưa đồng nghĩa ngày hiệu lực fact đã xác minh.',f"Nguồn 1: {z['resolutions_complete']}/{z['resolutions_total']} nghị quyết hoàn tất trích xuất; định danh còn chờ.",'Nguồn 2–5 còn thiếu danh tính, chức vụ hoặc quan hệ tại T1/T2.','Nguồn 6–7: giữ phạm vi cũ; thời gian quét chung chưa chứng minh đủ.']
 b=['2. Mẫu lịch sử: chưa phải mẫu cuối của universe mới','Nguồn          N      PASS      FAIL   CHƯA XÁC MINH   Wilson / dự kiến']
 for src in map(str,range(1,8)):
  r=h[src];b.append(f"{src:<12} {r['n']:>3} {r['pass']:>9} {r['fail']:>9} {r['unverified']:>15}      NA / NA")
 b += [f"UNKNOWN C1/C2/C3/C4/C5: {z['conditions_unknown'].get('C1',0)}/{z['conditions_unknown'].get('C2',0)}/{z['conditions_unknown'].get('C3',0)}/{z['conditions_unknown'].get('C4',0)}/{z['conditions_unknown'].get('C5',0)}."]
 b += ['Không ngoại suy mẫu nguồn 1 cũ; chưa chốt universe từng nguồn.','C1–C5 chưa đủ evidence; 5 trường hợp C5 chờ cô quyết định.','3. Đối chiếu ngưỡng: chưa chứng minh đạt VI-POP / VI-TI / VI-UPD.','VI-POP ≥600 câu; nhóm P17/P27/P495 ≤20%.', 'VI-TI ≥300 câu, ≥150 New; ≥50% câu có hop N; hành chính ≤60%.','VI-UPD ≥200 câu, ≥150 Updated; 1 hop U; hành chính, nhân sự mỗi nhóm ≥30%.','Không ngoại suy số câu từ số ID candidate hoặc mẫu cũ.','4. Popularity: co-occurrence từ vựng, không xác minh quan hệ.',f"Mẫu {p['facts']} fact; nhóm P17/P27/P495: {p['restricted']}/{p['facts']}.",f"fact_pop fallback 2022: {c['fact_pop_near_T1']}; 2026: {c['fact_pop_2026']}; F/R: {c['F_R']}.",f"vi_views: {c['vi_views_2024']}; inlinks: {c['vi_inlinks']}; sitelinks T1: {c['sitelinks_T1']}; en_views: {c['enwiki_views_2024']}.",f"bot_stub trên {p['subjects']} chủ thể: true={p['bot'].get('true',0)}, false={p['bot'].get('false',0)}, unknown={p['bot'].get('unknown',0)}.",f"2022 vs 2026: rho={p['historical_vs_2026_spearman']:.3f}, N={p['historical_vs_2026_n']}; alias lịch sử chưa xác minh."]
 def fmt(cell):return ('NA' if cell['rho'] is None else f"{cell['rho']:.2f}")+'/'+str(cell['n'])
 d=['5. Spearman: 5 chỉ số, mỗi ô là rho/N','Chỉ dùng fact có vi_views đủ 12 tháng; ID fact có thể chung chủ thể.','Thứ tự: fact_pop 2022, vi_views, inlinks, sitelinks T1, enwiki views.','TRƯỚC KHI LOẠI BOT (rho/N):']
 for i,k in enumerate(KEYS):d.append(str(i+1)+'  '+'  '.join(f'{fmt(z["matrix_before"][k][j]):>10}' for j in KEYS))
 d.append('SAU KHI LOẠI bot_stub=true (rho/N):')
 for i,k in enumerate(KEYS):d.append(str(i+1)+'  '+'  '.join(f'{fmt(z["matrix_excluding_true"][k][j]):>10}' for j in KEYS))
 d.append('DELTA RHO SAU - TRƯỚC (NA nếu một hệ số thiếu):')
 for i,k in enumerate(KEYS):
  vals=[]
  for j in KEYS:
   before=z['matrix_before'][k][j]['rho'];after=z['matrix_excluding_true'][k][j]['rho']
   vals.append('NA' if before is None or after is None else f'{after-before:.2f}')
  d.append(str(i+1)+'  '+'  '.join(f'{v:>10}' for v in vals))
 d += ['UNKNOWN được giữ lại; chưa thể kết luận bot không ảnh hưởng.','Alias lấy sau snapshot 2026; chưa xác minh là alias lịch sử.','Theo loại: true/false/unknown; tỷ lệ true chỉ tính trên số đã rõ.']
 for t,v in sorted(p['bot_by_type'].items()):
  true=v.get('true',0);false=v.get('false',0);unknown=v.get('unknown',0)
  rate='NA' if true+false==0 else f'{100*true/(true+false):.1f}%'
  d.append(f'{t}: {true}/{false}/{unknown}; true/đã rõ {rate}; unknown {unknown}/{true+false+unknown}')
 changes=[]
 for i,k in enumerate(KEYS):
  for j in KEYS[i+1:]:
   rho_before=z['matrix_before'][k][j]['rho'];rho_after=z['matrix_excluding_true'][k][j]['rho']
   if rho_before is not None and rho_after is not None:changes.append((abs(rho_after-rho_before),k,j))
 if changes:
  delta,k,j=max(changes);d.append(f'Max |delta rho|: {k}/{j} = {delta:.4f}; còn nhiều UNKNOWN.')
 d.append('Lượt xem thiếu tháng để NA; N hợp lệ ghi trong từng ô.')
 e=['6. Vấn đề chưa giải quyết và phương án cần cô quyết định','• Dump 2022 đã EOF; alias lịch sử chưa xác minh.',f"• NQ 1657: {sum(1 for x in (WEEK5/'work'/'bulk_20261220'/'entity_catalog.jsonl').open(encoding='utf8') if 'PRE_ARRANGEMENT_CONTEXT_T1_UNCONFIRMED' in x)} tiền thân; {sum(1 for x in (WEEK5/'work'/'batch1000_20261220'/'parent_mapping.jsonl').open(encoding='utf8'))} cấp tỉnh đã đối chiếu.",'• Bộ, tỉnh sau hợp nhất: xác nhận tính liên tục của chủ thể.','• Đơn vị không sắp xếp: chứng minh cấp trên trực tiếp T1 và T2.','• F/R: hỏi quy tắc với fact_pop bằng median khi median > 0.','• C5: xin quyết định cách hỏi “tiền thân còn lại”.','• Nguồn 1: rà những khoản thiếu, phạm vi và trùng ngữ nghĩa.','• Nguồn 2–5: hoàn thiện nguồn nhân sự, ngày và các giá trị giữa kỳ.','• Nguồn 6–7: giữ phạm vi cũ; nhật ký thời gian chưa đầy đủ.','• Fact ngày literal: biểu diễn giá trị ngày, không coi là QID.','• VI-UPD: tiếp tục tính đủ Updated; không tự coi mẫu cũ đại diện.','• Ngày nghị quyết có hiệu lực và ngày chính quyền hoạt động tách riêng.',f"• {z['scoped_identity']['identity_counts']['both']} fact có 2 đầu theo phạm vi; {z['scoped_identity']['duplicate_groups_merged']} nhóm trùng đã gộp.",'• 577 tiền thân chỉ có mã cục bộ nghị quyết; chưa unique toàn cục.','• Chưa xác nhận gate PASS hoặc universe hoàn tất.']
 e.insert(1, f'NQ 1655 khoản 62-63: {corroborated} lượt Phường 6 có nguồn đối chiếu;')
 e.insert(2, '  chỉ xác nhận địa phương, chưa xác minh đầy đủ fact.')
 e.insert(3, f"1.354 tín hiệu: {batch['MATCHED_EXISTING']} khớp cũ; {batch['MISSING_FACT']} + {len(read(WEEK5/'work'/'task13_execution_20261214'/'new_candidates.jsonl'))} bổ sung tạm từ NQ 1656;")
 e.insert(4, "  Gộp 9 dòng trùng chính xác; định danh còn chờ.")
 e.insert(5, f"Rà {len(parents)} khoản/34 nghị quyết; sửa tên trong {len(fixes)} dòng.")
 e.insert(6, 'NQ 1684: 13 Updated đơn vị giữ nguyên, cần xác minh.')
 e.insert(7, '250 tín hiệu: 249 bổ sung, 1 sửa; dedup chưa xong.')
 e.insert(8, 'NQ 1679: Hải Hòa - hai nguồn chính thức mâu thuẫn.')
 e.insert(9, 'Nguồn 5: 4/68 vị trí có bằng chứng hai mốc; 3 ngày sơ bộ.')
 e.insert(10, 'Nguồn 4: 10/14 có kết luận sơ bộ; 4 bộ chưa rõ.')
 e.insert(11, f"NQ 1655: {z['source1_1655_scoped']['raw_triples']} triple thô; 63 đơn vị mới;")
 e.insert(12, f"{z['resolutions_complete']} NQ \u0111\u00e3 r\u00e0: {z['scoped_raw_total']:,} triple th\u00f4 ({z['scoped_raw_total']-z['scoped_raw_updated']:,} New, {z['scoped_raw_updated']} Updated).")
 checkpoint=json.loads((WEEK5/'work'/'task3_historical_probe_20261213'/'scan'/'checkpoint.json').read_text(encoding='utf8'))
 pages=format(checkpoint['pages_eligible'],',').replace(',','.'); sentences=format(checkpoint['sentences'],',').replace(',','.')
 e.insert(13, f'Dump 2022: {pages} bài / {sentences} câu; EOF={checkpoint["eof"]}.')
 return [a,b,d,e]
RENDER=r'''import sys,json,fitz
x=json.load(sys.stdin);doc=fitz.open();fontpath='C:/Windows/Fonts/consola.ttf';font=fitz.Font(fontfile=fontpath)
for i,lines in enumerate(x['pages']):
 p=doc.new_page(width=842,height=595);p.insert_font(fontname='CO',fontfile=fontpath);y=30
 for line in lines:
  if y>560 or font.text_length(line,fontsize=10.5)>790:raise ValueError(('overflow',i+1,line))
  p.insert_text((24,y),line,fontname='CO',fontsize=10.5);y+=17
 p.insert_text((790,580),str(i+1)+'/4',fontname='CO',fontsize=8)
doc.save(x['path'],garbage=3,deflate=True);doc.close()
'''
CHECK=r'''import sys,json,fitz
x=json.load(sys.stdin);d=fitz.open(x['path']);assert len(d)==len(x['pages'])==4
for i,p in enumerate(d):
 t=' '.join(p.get_text().split()).replace('‐','-')
 for line in x['pages'][i]:
  if ' '.join(line.split()).replace('‐','-') not in t:raise ValueError((i+1,line))
print(json.dumps({'pages':len(d),'matched_lines':sum(map(len,x['pages']))},ensure_ascii=False))
'''
def main():
 z=calculate();pages=report(z)
 if '--pdf' in sys.argv:
  proc=subprocess.run(['python','-X','utf8','-c',RENDER],input=json.dumps({'path':str(P/'bao_cao_tuan5.pdf'),'pages':pages},ensure_ascii=False),text=True,encoding='utf8',capture_output=True)
  if proc.returncode:raise RuntimeError(proc.stderr)
 if '--check-pdf' in sys.argv:
  proc=subprocess.run(['python','-X','utf8','-c',CHECK],input=json.dumps({'path':str(P/'bao_cao_tuan5.pdf'),'pages':pages},ensure_ascii=False),text=True,encoding='utf8',capture_output=True)
  if proc.returncode:raise RuntimeError(proc.stderr)
  print(proc.stdout.strip(),file=sys.stderr)
 print(json.dumps(z,ensure_ascii=False,indent=2))
if __name__=='__main__':main()






