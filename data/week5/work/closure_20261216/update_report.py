from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
a="'limitations':['Universe incomplete; counts by ID are not semantic dedup.'"
b="'source4_endpoint_review':dict(collections.Counter(r['classification'] for r in read(WEEK5/'work'/'closure_20261216'/'source4_t2_ministries_reconciled.jsonl'))),'limitations':['Universe incomplete; counts by ID are not semantic dedup.'"
assert a in s;s=s.replace(a,b)
a=" e.insert(10, 'Nguồn 4: lập bảng 14 bộ T2; ngày và danh tính chưa chốt.')"
b=" e.insert(10, 'Nguồn 4: 8/14 vị trí có kết luận sơ bộ; 6 còn chưa rõ.')\n e.insert(11, 'NQ 1655: 61/63 khoản khớp tập tên; danh tính chưa chốt.')"
assert a in s;s=s.replace(a,b);s=s.replace(" e.insert(11, 'Dump 2022: 48.500 bài / 2.210.011 câu; EOF chưa đạt.')", " e.insert(12, 'Dump 2022: ít nhất 69.500 bài / 2.459.065 câu; EOF chưa đạt.')")
p.write_text(s,encoding='utf8')
