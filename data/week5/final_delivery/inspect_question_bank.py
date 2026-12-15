import zipfile,xml.etree.ElementTree as E,collections,json,pathlib
p='data/MINTQA_QUESTION_BANK.xlsx';z=zipfile.ZipFile(p);ns={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'};shared=[''.join(t.text or '' for t in v.findall('.//x:t',ns)) for v in E.fromstring(z.read('xl/sharedStrings.xml')).findall('x:si',ns)];root=E.fromstring(z.read('xl/worksheets/sheet1.xml'));rows=[]
for row in root.findall('.//x:sheetData/x:row',ns):
 if int(row.get('r','0'))<6:continue
 cells={}
 for c in row.findall('x:c',ns):
  col=''.join(x for x in c.get('r','') if x.isalpha());v=c.find('x:v',ns)
  if v is not None and v.text is not None:cells[col]=shared[int(v.text)] if c.get('t')=='s' else v.text
 if cells.get('B'):rows.append(cells)
summary={'source':p,'sheet':'Kho câu hỏi','questions_with_text':len(rows),'quality':dict(collections.Counter(x.get('D','missing') for x in rows)),'hop':dict(collections.Counter(x.get('E','missing') for x in rows)),'verified_state':dict(collections.Counter(x.get('N','missing') for x in rows)),'limitation':'Workbook is draft question bank; no confirmed mapping to VI-POP, VI-TI or VI-UPD and no proof all facts satisfy the week-5 rules.'}
pathlib.Path('data/week5/final_delivery/question_bank_inventory.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(summary,ensure_ascii=False,indent=2))