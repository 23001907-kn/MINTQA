def test_historical_stage_against_original_inputs():
    import json,pathlib,collections
    W=pathlib.Path('data/week5');O=W/'work/task13_execution_20261214';D=W/'delivery_current';S=O/'stage'
    read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
    a=read(W/'work/task13_completion_20261213/delivery_stage/candidate_facts_20_fields.jsonl');b=read(S/'candidate_facts_20_fields.jsonl');new=read(O/'new_candidates.jsonl');ev=read(O/'evidence.jsonl')
    assert b[:len(a)]==a and b[len(a):]==new and len(new)==len(ev)==146
    assert all(len(x)==20 and x['check_result']=='UNVERIFIED' and x['subject_qid'] is None and x['object_qid'] is None and x['effective_date'] is None for x in new)
    assert len({x['fact_id'] for x in b})==len(b) and {x['fact_id'] for x in new}=={x['fact_id'] for x in ev}
    assert all(x['quote'] and x['signed_pdf_sha256'] and x['signed_pdf_pages'] for x in ev)
    p=read(W/'work/task13_completion_20261213/delivery_stage/popularity_results.jsonl');q=read(S/'popularity_results.jsonl');assert len(p)==len(q)==1000
    changes=[(x,y) for x,y in zip(p,q) if x!=y];assert len(changes)==5
    assert {x['subject_qid'] for x,y in changes}=={'Q10809961','Q10810559','Q10826616','Q10829017'}
    for x,y in changes:
     assert x['bot_stub']=='unknown' and y['bot_stub']=='false'
     assert all(x.get(k)==y.get(k) for k in set(x)|set(y) if k not in {'bot_stub','bot_stub_missing_reason','bot_stub_evidence','missing_reasons'})
     assert all(v==y.get('missing_reasons',{}).get(k) for k,v in x.get('missing_reasons',{}).items() if k!='bot_stub')
    r=read(W/'work/task2_deep_batch_20261213/sample_reviews_updated.jsonl');assert collections.Counter(x['verdict'] for x in r)=={'PASS':7,'UNVERIFIED':70}
    print('PASS:',len(a),'->',len(b),'candidate; 146 evidence; 5 bot fact rows; task2 preserved')
    
