"""Source 7: reproducible bounded log retrieval; never mutate old runs."""
import argparse,datetime,hashlib,json,pathlib,sys,time,urllib.parse,urllib.request,urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCOPE=ROOT/'data/week5/runs/prompt09a_20261209/scope_locked.json'
ENDPOINT='https://vi.wikipedia.org/w/api.php'
def fetch_page(params, timeout=20):
    url=ENDPOINT+'?'+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={'User-Agent':'MINTQA-VI-Research/0.1 (Vietnamese benchmark audit)'})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            status=response.status
            body=response.read()
        obj=json.loads(body.decode('utf-8'))
        if 'error' in obj: return url,status,None,obj['error']
        return url,status,obj,None
    except urllib.error.HTTPError as e:
        return url,e.code,None,str(e)
    except (urllib.error.URLError,TimeoutError,OSError,ValueError) as e:
        return url,None,None,str(e)
def select_params(scope, quarter, continuation=None):
    params={**scope['query'],'lestart':quarter['start'],'leend':quarter['end']}
    if continuation: params.update(continuation)
    return params
def run(out):
    scope=json.loads(SCOPE.read_text(encoding='utf8'))
    out.mkdir(exist_ok=False,parents=True)
    start=datetime.datetime.now(datetime.timezone.utc)
    attempts=[]; logs=[]; summary=[]; globally_blocked=False
    for q in scope['quarters']:
        cont=None; batches=0; quarter_logs=0; status='unattempted'
        if globally_blocked:
            summary.append({'quarter':q['name'],'requests':0,'batches':0,'logs':0,'status':'not_attempted_prior_network_block'})
            continue
        for index in range(1,scope['max_pages_per_quarter']+1):
            params=select_params(scope,q,cont)
            obj=None; err=None
            for retry in range(2):
                begin=datetime.datetime.now(datetime.timezone.utc).isoformat()
                url,http_status,obj,err=fetch_page(params)
                attempts.append({'quarter':q['name'],'batch_index':index,'retry':retry,'url':url,'params':params,'at_utc':begin,'http_status':http_status,'error':err,'access_status':'ok' if obj is not None else 'error'})
                if obj is not None: break
                if http_status is not None and http_status not in (429,500,502,503,504): break
            if obj is None:
                status='request_failed'
                if http_status is None: globally_blocked=True
                break
            batch=obj.get('query',{}).get('logevents')
            if not isinstance(batch,list):
                status='invalid_response_no_logevents'; break
            batches+=1
            for row in batch:
                if row.get('ns')!=0:
                    continue
                logs.append({'logid':row.get('logid'),'pageid':row.get('pageid'),'title':row.get('title'),'timestamp_utc':row.get('timestamp'),'type':row.get('type'),'action':row.get('action'),'ns':row.get('ns'),'details':row.get('params'),'request_url':url,'request_params':params,'batch_index':index,'quarter':q['name'],'continuation_sent':cont,'access_status':'ok'})
                quarter_logs+=1
            cont=obj.get('continue')
            status='more_available_at_cap' if cont else 'exhausted'
            if not cont:break
        summary.append({'quarter':q['name'],'requests':sum(x['quarter']==q['name'] for x in attempts),'batches':batches,'logs':quarter_logs,'status':status,'next_continue':cont})
    for name,items in [('requests.jsonl',attempts),('logs.jsonl',logs)]:
        with (out/name).open('x',encoding='utf8',newline='\n') as f:
            for item in items:f.write(json.dumps(item,ensure_ascii=False)+'\n')
    end=datetime.datetime.now(datetime.timezone.utc)
    stats={'started_utc':start.isoformat(),'finished_utc':end.isoformat(),'wall_seconds':(end-start).total_seconds(),'api_requests':len(attempts),'failed_requests':sum(x['access_status']=='error' for x in attempts),'successful_batches':sum(x['batches'] for x in summary),'logs_received':len(logs),'unique_log_ids':len({x['logid'] for x in logs if x['logid'] is not None}),'quarters':summary,'articles_classified':0,'independent_candidates':0,'facts':0,'fact_note':'No facts are asserted by retrieval; article and independent source review required.','scope_sha256':hashlib.sha256(SCOPE.read_bytes()).hexdigest()}
    (out/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(stats,ensure_ascii=True))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    run(pathlib.Path(args.output))

