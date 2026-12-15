import pathlib,subprocess,sys
p=pathlib.Path('data/week5/work/task13_execution_20261214')
for k,target in [('stage/summary.py','summary.json'),('data/week5/delivery_current/summary.py','delivery_summary.json')]:
 script=str(p/k) if k.startswith('stage') else k
 z=subprocess.run([sys.executable,'-X','utf8',script],capture_output=True,text=True,encoding='utf8',check=True)
 (p/target).write_text(z.stdout,encoding='utf8')
