import sys,json,shutil,time,contextlib,io
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent/'review_1214'
L=D.parents[1]
sys.path.insert(0,str(D.parent))
import harness as h
import course_api,restore_best
h.ROOT=h.common.ROOT=h.common.LAB=h.official.LAB=course_api.ROOT=D
base={'q21':L/'q21','q17':L/'q17_ics','q5':L/'q5_r90'}
def save(f,obj):
    f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def load(f):return json.loads(f.read_text())
def tasks():
    result={}
    for t in [*base,'q9']:
        task=h.request('/api/judge/tasks/current?query_id=tpch_'+t)['task']
        result[t]={k:task[k] for k in ['task_id','status','result']}
        print(t,task['status'],task['task_id'],task['result'].get('historical_best_score'))
        assert task['status'] in ('succeeded','failed','cancelled')
    return result
def init():
    before=tasks()
    save(D/'initial_tasks.json',before)
    cat=h.catalog()
    save(D/'initial_catalog.json',cat)
    for tag,source in base.items():
        f=D/tag
        f.mkdir(exist_ok=True)
        best=load(source/'LATEST_BEST.json')
        assert before[tag]['result']['historical_best_score']==best['official_score']
        save(f/'previous.json',best)
        best['files']={k:str(source/v) for k,v in best['files'].items()}
        if tag=='q5':
            best['files']['catalog']=str(D/'initial_catalog.json')
            assert {x['index_name']:x['indexdef'] for x in cat['indexes']}==load(R/'q5_state.json')['original']['indexes']
        save(f/'LATEST_BEST.json',best)
        shutil.copyfile(best['files']['config'],f/'settings.conf')
    assert before['q9']['result']['query_score']==100
def stage(tag,prefix):
    f=D/tag
    if tag=='q21': ddls=load(L/'gemini_tests/q21/late_indexes.json')
    elif tag=='q17': ddls=load(R/'q17_state.json')['indexes']
    else: ddls=[x['indexdef'] for x in load(D/'initial_catalog.json')['indexes'] if x['index_name'].startswith('idx_2024201568_')]
    h.set_indexes('tpch_'+tag,prefix+'_clean',[])
    h.stage(tag,prefix,ddls,'settings.conf')
    print('SHOW',h.sql('SHOW shared_buffers')[0],flush=True)
    assert not any(x.get('pending_restart') for x in h.catalog()['settings'])
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='start':
        assert not (D/'initial_tasks.json').exists()
        h.common.LAB=L
        h.common.login()
        h.common.LAB=D
        init()
        stage('q21','cloud21')
    if mode=='stage':
        assert sys.argv[2] in base
        stage(*sys.argv[2:4])
    if mode=='status': tasks()
    if mode=='restore': print(restore_best.restore_q5_best(sys.argv[2]))
