from pathlib import Path
import sys,json,datetime,ast
D=Path(__file__).resolve().parent
L=D.parents[1]
sys.path.insert(0,str(L/'remaining'))
import common,course_api
from experiment import sql
repair=sys.argv[1:]==['restore']
out=D/('local_20261215_024442' if repair else datetime.datetime.now().strftime('local_%Y%m%d_%H%M%S'))
if not repair:
    out.mkdir()
    (out/'q17').mkdir()
common.LAB=common.ROOT=course_api.ROOT=out
def save(name,obj):
    (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False))
def state():
    return json.loads(sql("""SELECT json_build_object('indexes',(SELECT json_object_agg(indexname,indexdef) FROM pg_indexes WHERE schemaname='public'),'settings',(SELECT json_object_agg(name,setting) FROM pg_settings WHERE name IN ('shared_buffers','max_parallel_workers_per_gather','max_parallel_workers','maintenance_work_mem','effective_cache_size','work_mem','jit','min_parallel_index_scan_size','min_parallel_table_scan_size','parallel_setup_cost','parallel_tuple_cost','random_page_cost')))""")[0])
def restore(snapshot):
    s=snapshot['settings']
    cfg=out/'snapshot.conf'
    base=(L/'q5_r90/round6/buffers16.conf').read_text()
    cfg.write_text(base.replace('maintenance_work_mem = 256MB','maintenance_work_mem = '+str(int(s['maintenance_work_mem'])//1024)+'MB').replace('max_parallel_workers = 1','max_parallel_workers = '+s['max_parallel_workers']))
    common.prepare('tpch_q17','snapshot_restore',cfg)
    actual=state()
    save('restored.json',actual)
    print('SHOW shared_buffers',sql('SHOW shared_buffers')[0])
    assert actual==snapshot
    print('All captured settings and indexes restored')
if repair:
    assert state()==json.loads((out/'after.json').read_text())
    restore(json.loads((out/'before.json').read_text()))
    sys.exit()
def query(p):
    return p.read_text().strip().rstrip(';')
queries={n:query(D/(n+'.sql')) for n in ['local_rows','once','flat_pairs']}
queries['best']=query(L/'gemini_tests/q17/lateral_sum.sql')
gold=query(L/'q17/original.sql')
fixture=next(ast.literal_eval(n.value) for n in ast.parse((L/'q17_ics/check_semantics.py').read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='base')
tests=[fixture,fixture.replace('Brand#23','X'),fixture.replace('20.00,-10.00','NULL::numeric,-10.00'),fixture.replace('20.00,-10.00',"'NaN'::numeric,-10.00"),fixture.replace('1.00,20.00',"1.00,'NaN'::numeric"),fixture.replace('9.00,100.00','9.01,100.00')]
assert len(set(tests))==6
checks=[f'WITH {fx}, g AS ({gold}), v AS ({q}) SELECT NOT EXISTS ((TABLE g EXCEPT ALL TABLE v) UNION ALL (TABLE v EXCEPT ALL TABLE g));' for fx in tests for q in queries.values()]
values=sql('\n'.join(checks))[0].splitlines()
assert values==['t']*len(checks),values
save('edges.json',dict(cases=tests,queries=list(queries),passed=len(values)))
print('edge checks',len(values),out)
before=state()
save('before.json',before)
ours=[k for k in before['indexes'] if k.startswith('idx_2024201568_')]
assert sorted(ours)==['idx_2024201568_q5_customer_nation','idx_2024201568_q5_order_supplier','idx_2024201568_q5_orders_1994']
assert before['settings']['shared_buffers']=='2048'
def configure(label,p,expected):
    common.prepare('tpch_q17',label,p)
    val=sql('SHOW shared_buffers')[0]
    print('SHOW shared_buffers',val)
    save(label+'.json',dict(shown=val,actual=state()['settings']))
    assert val==expected
try:
    configure('wide',L/'gemini_tests/q17/wide768.conf','768MB')
    steps=['BEGIN',"SET LOCAL lock_timeout='3s'"]+['DROP INDEX public.'+k for k in ours]+[query(D/'q17_index_1.sql')]
    def record(k,q):
        steps.extend(["SELECT 'BEGINRESULT_"+k+"'",q])
    record('index',"select pg_relation_size('idx_2024201568_q17_part_par')")
    record('reference',gold)
    for name,q in queries.items():
        record(name,q)
    for mode,key in [(1,'best'),(0,'local_rows'),(0,'once'),(0,'flat_pairs'),(0,'best'),(1,'best')]:
        steps.append('SET LOCAL max_parallel_workers_per_gather='+str(mode))
        record('plan_'+str(len(steps))+'_'+key,'EXPLAIN (ANALYZE,BUFFERS,SETTINGS,TIMING OFF,FORMAT JSON) '+queries[key])
    steps.append('ROLLBACK')
    raw=sql(';\n'.join(steps)+';',timeout=500)[0]
    summary={}
    def walk(n):
        yield n
        for c in n.get('Plans',[]):yield from walk(c)
    for block in raw.split('BEGINRESULT_')[1:]:
        name,data=block.strip().split('\n',1)
        if name.startswith('plan_'):
            doc=json.loads(data)
            save(name+'.json',doc)
            n=doc[0]['Plan']
            data=dict(ms=doc[0]['Execution Time'],reads=n['Shared Read Blocks'],hits=n['Shared Hit Blocks'],temp=n['Temp Written Blocks'],line_scans=[x['Actual Loops'] for x in walk(n) if x.get('Relation Name')=='lineitem'],workers=[x['Workers Launched'] for x in walk(n) if 'Workers Launched' in x])
        summary[name]=data
        print(name,data)
    save('results.json',summary)
    assert all(summary[k]==summary['reference']=='3295493.512857142857' for k in queries)
finally:
    restore(before)
