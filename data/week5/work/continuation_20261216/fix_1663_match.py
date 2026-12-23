from pathlib import Path
p=Path('data/week5/work/continuation_20261216/nq1663_batch.py');s=p.read_text(encoding='utf8')
s=s.replace("norm(r['subject'])==norm(f['subject']) and norm(r['object'])==norm(f['object'])", "r['subject'].casefold()==parent['subject'].casefold() and norm(r['object'])==norm(f['object'])")
p.write_text(s,encoding='utf8')
