import sys,pathlib,json,subprocess,time
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));sys.path.insert(0,str(root/'round4'))
from course_api import local_action
from experiment import measure,sql
from counters import snapshot,delta
for name in ['buffers128','buffers256']:
 local_action('r4_'+name+'_config','/api/v1/config',{'config_text':(root/f'round4/{name}.conf').read_text()})
 subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
 for attempt in range(30):
  try:
   actual,_,_=sql("SELECT json_build_object('shared_buffers',pg_size_bytes(current_setting('shared_buffers')),'enable_parallel_hash',current_setting('enable_parallel_hash'))")
   state=json.loads(actual);break
  except Exception:
   if attempt==29:raise
   time.sleep(1)
 expected={'buffers768':768*1024**2,'buffers512':512*1024**2,'buffers1024':1024**3,'buffers128':128*1024**2,'buffers256':256*1024**2}[name]
 assert state['shared_buffers']==expected,state
 assert state['enable_parallel_hash']=='on',state
 print(name,'configuration active',state,flush=True)
 before=snapshot()
 try:measure('r4_'+name,root/'round3/double_initarray.sql',{'statement_timeout':'45000'},3)
 except Exception as e:print(name,str(e),flush=True)
 after=snapshot();d=delta(before,after)
 (root/f'round4/{name}_counters.json').write_text(json.dumps({'before':before,'after':after,'delta':d},indent=2))
 m=json.loads((root/f'runs/r4_{name}/metadata.json').read_text())
 print(name,'counters',json.dumps(d),flush=True)
 with (root/'round4/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：后三次中位{m.get('warm_median_ms','失败/超时')}ms，缓存/CPU/块I/O计数保存；追加128→256MiB试验。\n")
