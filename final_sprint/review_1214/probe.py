from pathlib import Path
import sys,json,re
D=Path(__file__).resolve().parent
L=D.parents[1]
sys.path.insert(0,str(L/'remaining'))
from experiment import sql
tag=sys.argv[1]
assert tag in ('q5','q17','q21')
queries={}
settings=[]
indexes=[]
if tag=='q17':
    settings=['parallel_setup_cost=0','parallel_tuple_cost=0',"work_mem='32MB'",'random_page_cost=1.1',"min_parallel_index_scan_size='8kB'"]
    indexes=["CREATE INDEX idx_2024201568_q17_part_filter ON part (p_partkey) WHERE p_brand='Brand#23' AND p_container='MED BOX'"]
    ranges=['p.p_partkey < 500000','p.p_partkey >= 500000 AND p.p_partkey < 1000000','p.p_partkey >= 1000000 AND p.p_partkey < 1500000','p.p_partkey >= 1500000']
    for name,branch in [('paired',"""SELECT SUM(i.price) AS revenue
FROM (
 SELECT p.p_partkey, AVG(l.l_quantity)*0.2 AS threshold,
        array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND {bound}
 GROUP BY p.p_partkey
) b CROSS JOIN LATERAL unnest(b.items) AS i(qty numeric,price numeric)
WHERE i.qty<b.threshold"""),('lateral',(L/'gemini_tests/q17/array_sum.sql').read_text().strip().rstrip(';').replace('/7.0 AS avg_yearly',' AS revenue')+' AND {bound}'),('window',(L/'gemini_tests/q17/lateral_sum.sql').read_text().strip().rstrip(';').replace('/7.0 AS avg_yearly',' AS revenue')+' AND {bound}')]:
        queries[name]='SELECT SUM(revenue)/7.0 AS avg_yearly FROM (\n'+'\nUNION ALL\n'.join(branch.format(bound=b) for b in ranges)+'\n) t'
elif tag=='q21':
    indexes=json.loads((L/'gemini_tests/q21/late_indexes.json').read_text())
    old=(L/'gemini_tests/q21/baseline.sql').read_text().strip().rstrip(';')
    for k,v in dict(control='l3.l_suppkey<>l1.l_suppkey',disjunction='(l3.l_suppkey<l1.l_suppkey OR l3.l_suppkey>l1.l_suppkey)',truth='(l3.l_suppkey<>l1.l_suppkey) IS TRUE',diff='l3.l_suppkey-l1.l_suppkey::bigint <> 0').items():
        queries[k]=old.replace('l3.l_suppkey<>l1.l_suppkey',v)
else:
    old=(L/'q5_r90/round3/double_initarray.sql').read_text().strip().rstrip(';')
    queries['control']=old
    queries['keyfirst']=old.replace('GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber','GROUP BY li.l_orderkey, li.l_linenumber, c.c_nationkey')
    for k,v in [('once',' AND k.l_orderkey >= o.o_orderkey'),('none',''),('singlecond',' AND (k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey) IS TRUE')]:
        queries[k]=queries['keyfirst'].replace(' AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey',v)
    queries['stream']=old.replace('JOIN lineitem k ON k.l_orderkey = o.o_orderkey\n    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey','JOIN LATERAL (SELECT DISTINCT x.l_suppkey FROM lineitem x WHERE x.l_orderkey=o.o_orderkey) k ON TRUE').replace('li.l_orderkey = k.l_orderkey','li.l_orderkey = o.o_orderkey').replace('MAX(li.l_extendedprice * (1 - li.l_discount))','li.l_extendedprice * (1 - li.l_discount)').replace('GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber','')
if tag=='q5' and 'reuse' in sys.argv:
    keys='c.c_nationkey, li.l_orderkey, li.l_linenumber'
    q=old.replace('SELECT '+keys,'SELECT DISTINCT ON ('+keys+') '+keys).replace('MAX(li.l_extendedprice * (1 - li.l_discount))','li.l_extendedprice * (1 - li.l_discount)').replace('GROUP BY '+keys,'ORDER BY '+keys)
    queries={'reuse':q,'reuse_late':q.replace('li.l_extendedprice * (1 - li.l_discount) AS line_revenue','li.l_extendedprice,li.l_discount').replace('SUM(hits.line_revenue)','SUM(hits.l_extendedprice*(1-hits.l_discount))')}
    tag='q5_reuse'
if tag=='q21' and 'late' in sys.argv:
    # Make the expensive semijoin depend on the finished order and supplier.
    v=queries['disjunction']
    queries={}
    for key,expr in {'order':'o.o_orderkey','both':'COALESCE(o.o_orderkey,l1.l_orderkey)','bounds':'o.o_orderkey AND l2.l_orderkey>=l1.l_orderkey AND l2.l_orderkey<=l1.l_orderkey'}.items():
        q=v.replace('l2.l_orderkey=l1.l_orderkey','l2.l_orderkey='+expr)
        queries['late_'+key]=q
        queries['late_'+key+'_or']=q.replace('l2.l_suppkey<>l1.l_suppkey','(l2.l_suppkey<l1.l_suppkey OR l2.l_suppkey>l1.l_suppkey)')
    tag='q21_late'
if tag=='q17' and 'outer' in sys.argv:
    settings.pop()
    queries={'outer_'+k:v for k,v in queries.items()}
    tag='q17_outer'
check="""SELECT json_build_object('buffers',current_setting('shared_buffers'),'indexes',(SELECT json_object_agg(indexname,indexdef) FROM pg_indexes WHERE schemaname='public'))"""
before=json.loads(sql(check)[0])
own=[k for k in before['indexes'] if k.startswith('idx_2024201568_')]
assert sorted(own)==['idx_2024201568_q5_customer_nation','idx_2024201568_q5_order_supplier','idx_2024201568_q5_orders_1994']
actions=['BEGIN',"SET LOCAL lock_timeout='3s'"]+['SET LOCAL '+s for s in settings]
if not tag.startswith('q5'):
    actions+=['DROP INDEX public.'+idx for idx in own]+indexes
actions+=["SELECT 'PLAN_' || '"+key+"'; EXPLAIN (VERBOSE, SETTINGS, FORMAT JSON) "+q for key,q in queries.items()]
actions+=['ROLLBACK']
result=sql(';\n'.join(actions)+';',timeout=600)[0]
after=json.loads(sql(check)[0])
assert before==after
(D/f'{tag}_state.json').write_text(json.dumps(dict(restored=True,original=before,settings=settings,indexes=indexes),indent=2))
for block in result.split('PLAN_')[1:]:
    key,data=block.split('\n',1)
    base=tag.split('_')[0]
    (D/f'{base}_{key}.sql').write_text(queries[key]+';\n')
    (D/f'{base}_{key}.json').write_text(data)
    def walk(n,d=0):
        kind=n['Node Type']
        if kind in ['Gather','Gather Merge','Append','WindowAgg','Nested Loop','Hash Join','Aggregate','Index Only Scan','Index Scan','Sort','Unique']:
            print(' '*d,kind,n.get('Alias',''),n.get('Join Type',''),n.get('Partial Mode',''),n['Plan Rows'],'P' if n['Parallel Aware'] else '')
        for c in n.get('Plans',[])[:1 if kind=='Append' else 99]:walk(c,d+1)
    print(key)
    walk(json.loads(data)[0]['Plan'])
