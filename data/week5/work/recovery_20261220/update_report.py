from pathlib import Path
p=Path('data/week5/delivery_current/summary.py'); s=p.read_text(encoding='utf8')
old="'• QID: xác minh thực thể cùng tên và Wikidata revision T1.'"
new="f\"• NQ 1657: {len(json.loads((WEEK5/'work'/'recovery_20261220'/'nq1657_identity_evidence.json').read_text(encoding='utf8')))} tiền thân có địa bàn cũ; định danh toàn NQ chưa xong.\""
assert s.count(old)==1
p.write_text(s.replace(old,new),encoding='utf8')
