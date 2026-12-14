import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from experiment import sql
q="""WITH groups AS MATERIALIZED (
 SELECT p.p_partkey,AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY p.p_partkey
)
SELECT SUM(x.price)/7.0 AS avg_yearly
FROM groups g CROSS JOIN LATERAL unnest(g.items) AS x(quantity numeric,price numeric)
WHERE x.quantity<0.2*g.mean_quantity;
"""
(ROOT/'group_array_record.sql').write_text(q);(ROOT/'group_array_inline.sql').write_text(q.replace('AS MATERIALIZED (','AS NOT MATERIALIZED ('))
q="""WITH means AS MATERIALIZED (
 SELECT p.p_partkey,0.2*AVG(l.l_quantity) AS cutoff
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY p.p_partkey
)
SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM means m CROSS JOIN LATERAL (
 SELECT SUM(l.l_extendedprice) AS revenue FROM lineitem l WHERE l.l_partkey=m.p_partkey AND l.l_quantity<m.cutoff
) v;
"""
(ROOT/'means_lateral.sql').write_text(q)
res=[]
for name in ['window','parallel_window2','parallel_twopass2','parallel_arrayrecord2','group_array_record','group_array_inline','means_lateral']:
 s,_,_=sql('EXPLAIN (VERBOSE,SETTINGS,FORMAT JSON) '+(ROOT/(name+'.sql')).read_text());p=json.loads(s);(ROOT/(name+'_allowed_parallel.plan.json')).write_text(json.dumps(p,indent=2));nodes=[]
 def walk(n,k=0):
  if n['Node Type'] in ['Gather','Gather Merge','Aggregate','Append','Index Only Scan','Index Scan','WindowAgg','Function Scan']:nodes.append({'depth':k,**{t:n[t] for t in ['Node Type','Partial Mode','Strategy','Parallel Aware','Workers Planned','Index Name','Plan Rows'] if t in n}})
  for x in n.get('Plans',[]):walk(x,k+1)
 walk(p[0]['Plan']);res.append({'name':name,'nodes':nodes});print(name,nodes,flush=True)
(ROOT/'allowed_parallel_plans.json').write_text(json.dumps(res,indent=2))
