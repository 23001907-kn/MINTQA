from pathlib import Path
p=Path('data/week5/work/task3_delivery_stage_20261213/summary.py')
s=p.read_text(encoding='utf8')
old=""" d += ['UNKNOWN được giữ lại; không thể kết luận bot không ảnh hưởng.','Alias lấy sau snapshot 2026; chưa xác minh là alias lịch sử.','Tỷ lệ bot theo loại và thay đổi lớn nhất: NA khi phần lớn UNKNOWN.',
        'Theo loại, số false/unknown (true=0; không suy từ UNKNOWN):',
        '; '.join(str(k)+' '+str(v.get('false',0))+'/'+str(v.get('unknown',0)) for k,v in sorted(p['bot_by_type'].items())),'Lượt xem thiếu tháng để NA; số cặp hợp lệ N ghi trong từng ô.']
"""
new=""" d.append('DELTA RHO SAU - TRƯỚC (NA nếu một hệ số thiếu):')
 for i,k in enumerate(KEYS):
  vals=[]
  for j in KEYS:
   before=z['matrix_before'][k][j]['rho'];after=z['matrix_excluding_true'][k][j]['rho']
   vals.append('NA' if before is None or after is None else f'{after-before:.2f}')
  d.append(str(i+1)+'  '+'  '.join(f'{v:>10}' for v in vals))
 d += ['UNKNOWN được giữ lại; chưa thể kết luận bot không ảnh hưởng.','Alias lấy sau snapshot 2026; chưa xác minh là alias lịch sử.','Theo loại: true/false/unknown; tỷ lệ true chỉ tính trên số đã rõ.']
 for t,v in sorted(p['bot_by_type'].items()):
  true=v.get('true',0);false=v.get('false',0);unknown=v.get('unknown',0)
  rate='NA' if true+false==0 else f'{100*true/(true+false):.1f}%'
  d.append(f'{t}: {true}/{false}/{unknown}; true/đã rõ {rate}; unknown {unknown}/{true+false+unknown}')
 changes=[]
 for i,k in enumerate(KEYS):
  for j in KEYS[i+1:]:
   rho_before=z['matrix_before'][k][j]['rho'];rho_after=z['matrix_excluding_true'][k][j]['rho']
   if rho_before is not None and rho_after is not None:changes.append((abs(rho_after-rho_before),k,j))
 if changes:
  delta,k,j=max(changes);d.append(f'Max |delta rho|: {k}/{j} = {delta:.4f}; còn nhiều UNKNOWN.')
 d.append('Lượt xem thiếu tháng để NA; N hợp lệ ghi trong từng ô.')
"""
assert old in s
s=s.replace(old,new)
s=s.replace('• Corpus gần T1: chọn bản cũ nhất thực sự tải được và ghi ngày.','• Dump 2026-03-01 đã tải, quét chưa xong; không phải T1.')
s=s.replace('Thiếu corpus lịch sử; F/R, median, zero T1 và Spearman T1–2026: NA.','Dump dự phòng chưa quét xong; F/R và Spearman: NA.')
p.write_text(s,encoding='utf8')
