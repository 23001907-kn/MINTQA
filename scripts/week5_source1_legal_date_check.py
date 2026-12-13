import fitz,re,pathlib,collections,json,hashlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');docs={}
for f in ['congbao_801_802.pdf','congbao_803_804.pdf','congbao_805_806.pdf']:
 with fitz.open(P/f) as d:t='\n'.join(p.get_text() for p in d)
 matches=list(re.finditer(r'Số:\s*(16(?:5[4-9]|[6-7][0-9]|8[0-7]))\s*/NQ',t))
 for i,m in enumerate(matches):
  s=t[m.start():matches[i+1].start() if i+1<len(matches) else len(t)];s=' '.join(s.split())
  passed=re.findall(r'thông qua ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})',s,re.I)
  effect=bool(re.search(r'Nghị quyết này có hiệu lực thi hành từ ngày được thông qua',s,re.I));operation=bool(re.search(r'(?:chính thức )?hoạt động từ ngày 01 tháng 7 năm 2025',s,re.I))
  docs[m[1]]={'passed_matches':passed,'effective_from_passed':effect,'operation_2025_07_01':operation,'gazette_file':f,'gazette_sha256':hashlib.sha256((P/f).read_bytes()).hexdigest()}
print('documents',len(docs),'passed',collections.Counter(str(v['passed_matches']) for v in docs.values()),'effective',sum(v['effective_from_passed'] for v in docs.values()),'operation',sum(v['operation_2025_07_01'] for v in docs.values()))
for n,v in sorted(docs.items()):
 if v['passed_matches']!=[('16','6','2025')] or not v['effective_from_passed'] or not v['operation_2025_07_01']:print(n,v)
assert len(docs)==34 and all(v['passed_matches']==[('16','6','2025')] and v['effective_from_passed'] and v['operation_2025_07_01'] for v in docs.values())
(P/'gazette_legal_dates.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
