from pathlib import Path
p=Path('data/week5/delivery_current/summary.py')
s=p.read_text(encoding='utf8')
a="tiền thân có địa bàn 2025; T1 chưa xác minh."
b="tiền thân và {sum(1 for x in (WEEK5/'work'/'global_bulk_20261220'/'contextual_fact_mapping.jsonl').open(encoding='utf8'))} lượt có ngữ cảnh; chờ đối chiếu liên nguồn."
assert s.count(a)==1
p.write_text(s.replace(a,b),encoding='utf8')
