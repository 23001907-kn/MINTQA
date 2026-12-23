from pathlib import Path
p=Path('data/week5/work/bulk_20261220/bulk_resolve.py');s=p.read_text(encoding='utf8');s=s.replace("+(w/'cao_bang_text_b.txt').read_text(encoding='utf8').splitlines()", "+(w/'cao_bang_text_b.txt').read_text(encoding='utf8').splitlines()+(w/'cao_bang_text_c.txt').read_text(encoding='utf8').splitlines()")
s=s.replace("; mapped={x['fact_id']", "; existing.update({x['fact_id']:x for x in json.loads((w/'resolved_identity.json').read_text(encoding='utf8'))}); mapped={x['fact_id']")
s=s.replace("3100000+i", "3100104+i")
s=s.replace("(w/'bulk_preview.json')", "(w/'bulk_preview2.json')")
Path('data/week5/work/bulk_20261220/bulk_resolve_round2.py').write_text(s,encoding='utf8')
