from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8').replace(" source5_matrix=read(WEEK5/'work'/'sprint02_20261217'/'source5_reconciled.jsonl')", " source5_matrix=read(WEEK5/'work'/'sprint02_20261217'/'source5_reconciled.jsonl')\n for entry in source5_matrix:\n  if entry['province']=='tỉnh Lạng Sơn' and entry['office']=='chủ tịch UBND':\n   entry['status']='UPDATED_CANDIDATE'  # See final closure evidence; not a C1-C5 verdict.")
p.write_text(s,encoding='utf8')
