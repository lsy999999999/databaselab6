import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from experiment import sql
selected="""SELECT l.l_partkey,l.l_quantity,l.l_extendedprice FROM lineitem l
 WHERE l.l_partkey=ANY(ARRAY(SELECT p.p_partkey FROM part p WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'))"""
q='WITH selected AS MATERIALIZED ('+selected+'''),means AS (
 SELECT l_partkey,AVG(l_quantity) AS mean_quantity FROM selected GROUP BY l_partkey
)
SELECT SUM(s.l_extendedprice)/7.0 AS avg_yearly FROM selected s JOIN means m ON m.l_partkey=s.l_partkey
WHERE s.l_quantity<0.2*m.mean_quantity;
'''
(ROOT/'batch_aggregate.sql').write_text(q)
q='SELECT SUM(w.l_extendedprice)/7.0 AS avg_yearly FROM (SELECT s.*,AVG(s.l_quantity) OVER(PARTITION BY s.l_partkey) AS mean_quantity FROM ('+selected+''') s) w WHERE w.l_quantity<0.2*w.mean_quantity;
'''
(ROOT/'batch_window.sql').write_text(q)
for name in ['batch_aggregate','batch_window']:
 for mode,settings in [('auto',{}),('bitmap',{'enable_indexscan':'off','enable_indexonlyscan':'off'}),('serial',{'max_parallel_workers_per_gather':'0'})]:
  s,_,_=sql('EXPLAIN (VERBOSE,SETTINGS,FORMAT JSON) '+(ROOT/(name+'.sql')).read_text(),settings);d=json.loads(s);(ROOT/f'{name}_{mode}.plan.json').write_text(json.dumps(d,indent=2));nodes=[]
  def walk(n,k=0):
   nodes.append({'depth':k,**{x:n[x] for x in ['Node Type','Strategy','Index Name','Relation Name','Plan Rows','Parallel Aware','Workers Planned'] if x in n}})
   for p in n.get('Plans',[]):walk(p,k+1)
  walk(d[0]['Plan']);print(name,mode,nodes,flush=True)
