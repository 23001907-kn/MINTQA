import fitz,re,pathlib
p=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
for n in ['congbao_801_802.pdf','congbao_803_804.pdf','congbao_805_806.pdf']:
 d=fitz.open(p/n);t='\n'.join(x.get_text() for x in d)
 m=list(re.finditer(r'Số:\s*(16(?:5[4-9]|[6-7][0-9]|8[0-7]))\s*/NQ',t))
 print(n,len(m),[x.group(1) for x in m])
 if m:print(repr(t[m[0].start():m[0].start()+120]))
