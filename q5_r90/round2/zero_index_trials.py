import pathlib,sys,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from experiment import sql,measure
from course_api import request
(root/'round2/zero_index_catalog.json').write_text(json.dumps(request('/api/v1/catalog?database=tpch_sf10',local=True),indent=2))
for name,path,settings in [('bounds1',root/'candidate_order_bounds.sql',{'max_parallel_workers_per_gather':'1'}),('sorted1',root/'round2/zero_index_sorted.sql',{'max_parallel_workers_per_gather':'1'})]:
 settings.update({'statement_timeout':'45000'})
 plan,_,_=sql('EXPLAIN '+path.read_text(),settings)
 (root/f'round2/zero_{name}.plan.txt').write_text(plan)
 print(plan,flush=True)
 try:measure('r2_zero_'+name,path,settings,1)
 except Exception as e:print(str(e),flush=True)
