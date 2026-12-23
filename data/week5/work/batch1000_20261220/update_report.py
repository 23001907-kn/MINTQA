from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
old="tiền thân và {sum(1 for x in (WEEK5/'work'/'global_bulk_20261220'/'contextual_fact_mapping.jsonl').open(encoding='utf8'))} lượt có ngữ cảnh; chờ đối chiếu liên nguồn."
new="tiền thân; {sum(1 for x in (WEEK5/'work'/'batch1000_20261220'/'parent_mapping.jsonl').open(encoding='utf8'))} cấp tỉnh đã đối chiếu."
assert s.count(old)==1;p.write_text(s.replace(old,new),encoding='utf8')
