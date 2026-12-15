from pathlib import Path
import shutil
P=Path('data/week5')
stage=P/'work/task1_delivery_1656_20261213'
for f in ['summary.py','popularity_results.jsonl']:shutil.copy2(P/'delivery_current'/f,stage/f)
p=stage/'summary.py';s=p.read_text(encoding='utf8')
old="batch=collections.Counter(x['status'] for x in read(WEEK5/'work'/'source1_batch_stage_20261213_v2'/'unmatched_1354_source_review_20261213.jsonl'))"
new="batch=collections.Counter(x['classification'] for x in read(WEEK5/'work'/'task1_semantic_scan_20261213'/'classifications.jsonl'))"
assert old in s;s=s.replace(old,new)
lines=s.splitlines()
for i,line in enumerate(lines):
 if "e.insert(3, f" in line and '1.354' in line:lines[i]=" e.insert(3, f\"1.354 tín hiệu: {batch['MATCHED_EXISTING']} đã có, {batch['MISSING_FACT']} bổ sung có đối chiếu;\")"
 if "e.insert(4, f" in line and "CROSS_RESOLUTION" in line:lines[i]=" e.insert(4, f\"  {batch['UNRESOLVED']} chưa phân xử; chưa kiểm chứng QID và New.\")"
assert any('batch[\'MISSING_FACT\']' in line for line in lines)
p.write_text('\n'.join(lines)+'\n',encoding='utf8')
