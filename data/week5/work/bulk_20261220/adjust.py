from pathlib import Path
p=Path('data/week5/work/bulk_20261220/bulk_resolve.py');s=p.read_text(encoding='utf8');s=s.replace("if len(districts)!=1:continue", "if len(districts)!=1 or re.search(r'\\((?:thành phố|thị xã)\\s+',m.group(3),flags=re.I):continue")
s=s.replace("text=normal(z['component_text']); match=[]", "number=re.search(r'nhập (?:nguyên trạng )?(\\d+) ĐVHC',z['quote'],flags=re.I)\n if not number or int(number.group(1))!=len(candidates): rejected.append((a['clause'],'proposal_count_mismatch'));continue\n text=normal(z['component_text']); match=[]")
p.write_text(s,encoding='utf8')
