import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from experiment import sql
cases=[('window','window',{}),('aggregate','aggregate',{}),('lateral_window','lateral_window',{}),('lateral_sum','lateral_sum',{}),('lateral_twopass','lateral_twopass',{}),('aggregate_filtered','aggregate_filtered',{}),('array_batch','array_batch',{})]
parallel={'max_parallel_workers_per_gather':'1','parallel_setup_cost':'0','parallel_tuple_cost':'0'}
for kind in ['window','lateral']:
 for count in [2,4]:cases.append((f'parallel_{kind}{count}',f'parallel_{kind}{count}',parallel))
res=[]
for name,file,settings in cases:
 q=(ROOT/(file+'.sql')).read_text()
 try:
  s,_,_=sql('EXPLAIN (VERBOSE,SETTINGS,FORMAT JSON) '+q,settings);p=json.loads(s);(ROOT/(name+'.plan.json')).write_text(json.dumps(p,indent=2));nodes=[]
  def walk(n):
   nodes.append({k:n[k] for k in ['Node Type','Strategy','Partial Mode','Plan Rows','Plan Width','Total Cost','Parallel Aware','Index Name','Workers Planned'] if k in n})
   for c in n.get('Plans',[]):walk(c)
  walk(p[0]['Plan']);rec={'name':name,'sql':file+'.sql','settings':settings,'nodes':nodes};res.append(rec)
  print(name,p[0]['Plan']['Total Cost'],[(n['Node Type'],n.get('Strategy'),n.get('Parallel Aware'),n.get('Workers Planned')) for n in nodes if n['Node Type'] in ['Gather','Gather Merge','Append','Aggregate','WindowAgg']],flush=True)
 except Exception as e:res.append({'name':name,'error':str(e)});print(name,str(e),flush=True)
(ROOT/'plan_summary.json').write_text(json.dumps(res,indent=2))
