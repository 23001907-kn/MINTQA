import fitz,json,pathlib
P=pathlib.Path('data/week5/runs/week5_completion_20261212');pages=json.loads((P/'report_lines.json').read_text(encoding='utf8'));doc=fitz.open()
for i,lines in enumerate(pages):
 page=doc.new_page(width=842,height=595);page.insert_font(fontname='CO',fontfile='C:/Windows/Fonts/consola.ttf');y=28
 for line in lines:
  if y>560:raise RuntimeError('page overflow '+str(i+1))
  if fitz.get_text_length(line,fontname='cour',fontsize=11)>790:raise RuntimeError('line overflow '+str(i+1)+':'+line)
  page.insert_text((24,y),line,fontname='CO',fontsize=11);y+=17
 page.insert_text((790,580),str(i+1)+'/4',fontname='CO',fontsize=8)
out=P/'bao_cao_tuan5.pdf';doc.save(out,garbage=3,deflate=True);doc.close()
d=fitz.open(out);assert len(d)==4
for i,page in enumerate(d):page.get_pixmap().save(str(P/f'preview_{i+1}.png'))
print('pages',len(d))