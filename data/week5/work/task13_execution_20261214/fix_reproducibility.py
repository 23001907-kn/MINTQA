from pathlib import Path
paths=[Path('data/week5/delivery_current/summary.py'),Path('data/week5/work/task13_execution_20261214/stage/summary.py')]
for p in paths:
 s=p.read_text(encoding='utf8')
 s=s.replace(" e.insert(3, '1.354 tín hiệu: 5 khớp cũ; 27 + 146 bổ sung tạm từ NQ 1656;')", " e.insert(3, f\"1.354 tín hiệu: {batch['MATCHED_EXISTING']} khớp cũ; {batch['MISSING_FACT']} + {len(read(WEEK5/'work'/'task13_execution_20261214'/'new_candidates.jsonl'))} bổ sung tạm từ NQ 1656;\")")
 s=s.replace(" e.insert(4, '  1.322 chưa chốt dedup; 146 đã trích, QID và New còn chờ.')", " e.insert(4, f\"  {batch['UNRESOLVED']} chưa chốt dedup; {len(read(WEEK5/'work'/'task13_execution_20261214'/'new_candidates.jsonl'))} đã trích, QID và New còn chờ.\")")
 p.write_text(s,encoding='utf8')
