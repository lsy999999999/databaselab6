from run import *
import statistics,hashlib
def verify(live=False):
    summary={}
    prev=load(D/'initial_tasks.json')
    for tag in base:
        f=D/tag
        best=load(f/'previous.json')
        if not (f/'candidates.json').exists():continue
        entries=[]
        for i,item in load(f/'candidates.json').items():
            name=item['name']
            receipt=f/f'official_result_{i}_raw.json'
            if not receipt.exists():
                assert not live
                continue
            t=load(receipt)
            signed=(f/(name+'_manifest.yaml')).read_text()
            a=load(f/f'official_submission_{i}.json')['task']
            assert a['manifest_text']==signed==t['manifest_text']==load(f/(name+'_draft.json'))['text']
            assert t['task_id']==a['task_id']
            assert load(f/(name+'_validation.json'))['valid']
            checks=load(f/(Path(item['sql']).stem+'_checks.json'))
            assert checks['sql_sha256']==hashlib.sha256((f/item['sql']).read_bytes()).hexdigest()
            r=t['result']
            v=r['timing']
            assert r['ok'] and t['status']=='succeeded'
            assert len(v['measured_runs_ms'])==5
            hot=statistics.median(v['measured_runs_ms'])
            eff=hot+5*v['setup_seconds']
            assert abs(eff-v['effective_seconds']*1000)<0.0001
            diff=eff-best['timing']['effective_seconds']*1000
            entries.append(dict(task=t['task_id'],name=name,hot_ms=hot,setup_s=v['setup_seconds'],node=r['node_id'],effective_ms=round(eff,6),delta_ms=round(diff,6),score=r['query_score'],boundaries=len(checks['passed_cases']),best=r['historical_best_score']))
        summary[tag]=entries
    result={'experiments':summary}
    if live:
        cur=tasks()
        assert cur['q9']['task_id']==prev['q9']['task_id']
        for tag in base:
            assert cur[tag]['task_id']==summary[tag][-1]['task']
            assert cur[tag]['result']['historical_best_score']==load(D/tag/'LATEST_BEST.json')['official_score']
        result.update(total=round(sum(s['result']['historical_best_score'] for s in cur.values()),2),q9_unchanged=True,restored=load(D/'q5/RESTORATION.json'))
        save(D/'final_tasks.json',cur)
        save(D/'VERIFIED.json',result)
    print(json.dumps(result,indent=2))
verify('live' in sys.argv)
