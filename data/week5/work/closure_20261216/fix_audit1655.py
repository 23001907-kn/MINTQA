from pathlib import Path
p=Path('data/week5/work/closure_20261216/audit_1655.py');s=p.read_text(encoding='utf8')
a=" p=parents[0]; matches=[r for r in facts if r['source_id']=='1' and r['relation']=='hình thành từ' and r['subject']==p['subject']]"
# Handle two documented editorial variations in the official text, with manually checked expected names.
s=s.replace(" cl=g['clause'];parents=[r for r in facts if r['fact_id']==f'S1-1655-{cl:03}-parent'];expected=parse(g['official_clause_text'])", " cl=g['clause'];parents=[r for r in facts if r['fact_id']==f'S1-1655-{cl:03}-parent'];expected=parse(g['official_clause_text'])\n if expected is None and cl in (13,38):\n  names={13:['xã Đất Mũi','xã Viên An','xã Tân Ân'],38:['xã Ninh Thạnh Lợi A','xã Ninh Thạnh Lợi']}[cl];expected=[{'object':x} for x in names]")
p.write_text(s,encoding='utf8')
