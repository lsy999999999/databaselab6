import pathlib,sys,subprocess,json,datetime,time
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from experiment import sql
out=root/'round6/diagnostics';source=root/'round3/double_initarray.sql'
def system_snapshot():
 cmd=['docker','exec','dbqo-pg-2024201568','sh','-c','cat /sys/fs/cgroup/io.stat /sys/fs/cgroup/cpu.stat /sys/fs/cgroup/memory.stat /sys/fs/cgroup/memory.events /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.pressure /sys/fs/cgroup/io.pressure /sys/fs/cgroup/cpu.pressure']
 s=subprocess.check_output(cmd,text=True)
 d={'raw':s,'counters':{},'io':{},'pressure':[]}
 for line in s.splitlines():
  x=line.split()
  if not x:continue
  if ':' in x[0] and '=' in line:d['io'][x[0]]={k:int(v) for k,v in [y.split('=') for y in x[1:]]}
  elif x[0] in ['some','full']:d['pressure'].append(dict(item.split('=') for item in x[1:]))
  elif len(x)==1:d['memory_current']=int(x[0])
  elif len(x)==2:d['counters'][x[0]]=int(x[1])
 return d
q="""SELECT json_build_object(
 'correlation',(SELECT json_agg(row_to_json(x)) FROM (SELECT tablename,attname,correlation FROM pg_stats WHERE schemaname='public' AND ((tablename='lineitem' AND attname IN ('l_orderkey','l_suppkey')) OR (tablename='orders' AND attname IN ('o_orderkey','o_orderdate'))))x),
 'sizes',(SELECT json_agg(row_to_json(x)) FROM (SELECT relname,pg_relation_size(oid) bytes FROM pg_class WHERE relnamespace='public'::regnamespace AND (relname IN ('lineitem','orders','customer','supplier','lineitem_pkey') OR relname LIKE 'idx_2024201568_q5_%'))x),
 'stats',(SELECT json_agg(row_to_json(x)) FROM (SELECT relname,heap_blks_read,heap_blks_hit,idx_blks_read,idx_blks_hit FROM pg_statio_user_tables WHERE relname IN ('lineitem','orders','customer','supplier'))x));"""
s,_,_=sql(q);(out/'layout_and_sizes.json').write_text(json.dumps(json.loads(s),indent=2))
results=[]
for i in range(3):
 name=f'baseline_{i+1}';before=system_snapshot();started=time.monotonic()
 s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,VERBOSE,SETTINGS,FORMAT JSON) '+source.read_text(),{'statement_timeout':'60000'})
 after=system_snapshot();plan=json.loads(s);(out/(name+'.plan.json')).write_text(json.dumps(plan,indent=2))
 d={'case':name,'execution_ms':plan[0]['Execution Time'],'wall_seconds':wall,'memory_before':before.get('memory_current'),'memory_after':after.get('memory_current'),'io_delta':{},'counter_delta':{},'nodes':[],'before':before,'after':after}
 for dev,v in after['io'].items():d['io_delta'][dev]={k:v[k]-before['io'].get(dev,{}).get(k,0) for k in v}
 for k,v in after['counters'].items():d['counter_delta'][k]=v-before['counters'].get(k,0)
 def walk(n):
  if 'Relation Name' in n:
   d['nodes'].append({k:n[k] for k in ['Node Type','Relation Name','Alias','Index Name','Actual Rows','Actual Loops','Actual Total Time','Shared Hit Blocks','Shared Read Blocks','Temp Read Blocks','Temp Written Blocks','Heap Fetches'] if k in n})
  for x in n.get('Plans',[]):walk(x)
 walk(plan[0]['Plan']);d['root_buffers']={k:v for k,v in plan[0]['Plan'].items() if 'Blocks' in k}
 (out/(name+'.json')).write_text(json.dumps(d,indent=2));results.append(d)
 print(json.dumps({k:d[k] for k in ['case','execution_ms','memory_before','memory_after','io_delta','root_buffers']}),flush=True)
 print(json.dumps({'cpu_usec':d['counter_delta'].get('usage_usec'),'cpu_user_usec':d['counter_delta'].get('user_usec'),'cpu_system_usec':d['counter_delta'].get('system_usec'),'throttled_usec':d['counter_delta'].get('throttled_usec'),'pgscan_direct':d['counter_delta'].get('pgscan_direct'),'pgsteal_direct':d['counter_delta'].get('pgsteal_direct'),'file_refaults':d['counter_delta'].get('workingset_refault_file')}),flush=True)
(out/'summary.json').write_text(json.dumps(results,indent=2))
