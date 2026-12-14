import sys,pathlib,json,subprocess,time
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));sys.path.insert(0,str(root/'round4'))
from course_api import local_action,request
from experiment import sql,measure
from counters import snapshot,delta
base=(root/'round2/group_nationkey_jitoff.conf').read_text()+'enable_parallel_hash = on\n'
cases=[('build512_workers1','512MB','1'),('build256_workers1','256MB','1'),('build512_workers2','512MB','2')]
idx='idx_2024201568_q5_order_supplier'
for name,mem,workers in cases:
 conf=base.replace('maintenance_work_mem = 512MB','maintenance_work_mem = '+mem).replace('max_parallel_workers = 2','max_parallel_workers = '+workers)
 (root/f'round4/{name}.conf').write_text(conf)
 local_action('r4_'+name+'_config','/api/v1/config',{'config_text':conf})
 actual,_,_=sql("SELECT pg_size_bytes(current_setting('shared_buffers'))")
 if actual!=str(1024**3):
  subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
  for ready in range(30):
   try:
    actual,_,_=sql("SELECT pg_size_bytes(current_setting('shared_buffers'))");break
   except Exception:
    if ready==29:raise
    time.sleep(1)
 assert actual==str(1024**3)
 observed,_,_=sql("SELECT json_build_object('maintenance',current_setting('maintenance_work_mem'),'global_workers',current_setting('max_parallel_workers'),'parallel_hash',current_setting('enable_parallel_hash'))")
 print(name,'actual config',observed,flush=True)
 assert json.loads(observed)['global_workers']==workers
 assert json.loads(observed)['maintenance']==mem
 assert json.loads(observed)['parallel_hash']=='on'
 beforecat=request('/api/v1/catalog?database=tpch_sf10',local=True)
 (root/f'round4/{name}_before_catalog.json').write_text(json.dumps(beforecat,indent=2))
 target=[i for i in beforecat['indexes'] if i['index_name']==idx];assert len(target)==1 and 'l_orderkey, l_suppkey' in target[0]['indexdef']
 ddl='CREATE INDEX '+idx+' ON lineitem (l_orderkey,l_suppkey)'
 local_action('r4_'+name+'_drop','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':'DROP INDEX '+idx})
 tempbefore,_,_=sql("SELECT json_build_object('temp_bytes',temp_bytes,'temp_files',temp_files) FROM pg_stat_database WHERE datname=current_database()")
 before=snapshot()
 try:
  local_action('r4_'+name+'_create','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':ddl})
 except Exception:
  # Restore the dropped student index before returning a failed build stage.
  local_action('r4_'+name+'_recovery','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':ddl})
  raise
 after=snapshot()
 tempafter,_,_=sql("SELECT json_build_object('temp_bytes',temp_bytes,'temp_files',temp_files) FROM pg_stat_database WHERE datname=current_database()")
 d={'before':before,'after':after,'delta':delta(before,after),'temp_before':json.loads(tempbefore),'temp_after':json.loads(tempafter),'api_timing':json.loads((root/f'actions/r4_{name}_create/timing.json').read_text())}
 (root/f'round4/{name}_build_counters.json').write_text(json.dumps(d,indent=2))
 print(name,json.dumps({'api_seconds':d['api_timing']['wall_seconds'],'delta':d['delta'],'temp_before':d['temp_before'],'temp_after':d['temp_after']}),flush=True)
 cat=request('/api/v1/catalog?database=tpch_sf10',local=True);(root/f'round4/{name}_catalog.json').write_text(json.dumps(cat,indent=2))
 measure('r4_'+name,root/'round3/double_initarray.sql',{'statement_timeout':'45000'},3)
 m=json.loads((root/f'runs/r4_{name}/metadata.json').read_text())
 with (root/'round4/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：相同窄索引，API建设墙钟{d['api_timing']['wall_seconds']:.3f}s；后三次查询中位{m['warm_median_ms']:.3f}ms。临时文件、块I/O与CPU原始计数已存；建设API墙钟不是正式计分。\n")
