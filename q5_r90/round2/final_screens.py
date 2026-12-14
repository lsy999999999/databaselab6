import sys,pathlib,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import measure
for name,ddl in [('drop_include90','DROP INDEX idx_2024201568_q5_order_supplier'),('restore_narrow','CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey,l_suppkey)')]:
 local_action('r2_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':ddl})
 print(name,'complete',flush=True)
cases=[('narrow_recheck','candidate_parallel_dedup.sql',{}),('narrow_jitoff','candidate_parallel_dedup.sql',{'jit':'off'}),('narrow_workers2','candidate_parallel_dedup.sql',{'max_parallel_workers_per_gather':'2'}),('narrow_costs','candidate_parallel_dedup.sql',{'parallel_setup_cost':'0','parallel_tuple_cost':'0','random_page_cost':'1.1','effective_io_concurrency':'200'}),('group_nationkey','round2/group_nationkey.sql',{})]
for name,file,settings in cases:
 settings['statement_timeout']='45000'
 try:measure('r2_'+name,root/file,settings,1)
 except Exception as e:print(name,str(e),flush=True)
 with (root/'round2/PROGRESS.md').open('a') as f:
  m=json.loads((root/f'runs/r2_{name}/metadata.json').read_text())
  f.write(f"\n- {name}：{m.get('warm_median_ms','失败')} ms（后续1次筛选），设置 {settings}，原始计划已保存。\n")
