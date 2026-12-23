from pathlib import Path
p=Path('data/week5/work/intensive_20261220/parse_annex.py');s=p.read_text(encoding='utf8');s=s.replace("r'\\|\\s*(\\d{5})\\s*\\|\\s*(.+?)\\s*\\|'", "r'\\|\\s*\\.?(\\d{5})\\.?\\s*\\|\\s*(.+?)\\s*\\|'");p.write_text(s,encoding='utf8')
