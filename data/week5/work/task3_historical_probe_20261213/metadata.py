import requests,json,pathlib
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213');u='https://archive.org/metadata/viwiki-20220501';r=requests.get(u,headers={'User-Agent':'MINTQA-VI academic research/1.0'},timeout=30);print(r.status_code)
j=r.json();fs=[{'name':x.get('name'),'size':x.get('size'),'sha1':x.get('sha1'),'md5':x.get('md5'),'format':x.get('format')} for x in j.get('files',[]) if 'pages-articles' in x.get('name','')]
print(json.dumps(fs,ensure_ascii=False,indent=2));(p/'archive_20220501_metadata.json').write_text(json.dumps({'url':u,'identifier':j.get('metadata',{}).get('identifier'),'files':fs},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
