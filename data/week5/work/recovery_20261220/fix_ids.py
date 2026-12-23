from pathlib import Path
for name in ('nq1657_clause1_identity.json','nq1657_identity_evidence.json','resolve_1657.py','resolve_1657_batch.py'):
 p=Path('data/week5/work/recovery_20261220')/name
 s=p.read_text(encoding='utf8').replace('VN-NEW-20261220-0001','VN-NEW-3000001').replace('VN-NEW-20261220-0002','VN-NEW-3000002').replace('VN-NEW-20261220-', 'VN-NEW-300')
 p.write_text(s,encoding='utf8')
