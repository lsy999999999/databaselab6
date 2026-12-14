import harness,json
p=harness.ROOT/'q5'
for n in [1,2]:
 r=harness.local_action('gem_q5_b2_diag'+str(n),'/api/v1/analyze',{'query_id':'tpch_q5','sql':(p/'b2.sql').read_text()});(p/('b2_diagnostic'+str(n)+'.json')).write_text(json.dumps(r,indent=2));rows=[]
 def f(x,d=0):
  rows.append({'depth':d,**{k:x[k] for k in ['Node Type','Alias','Index Name','Actual Rows','Actual Loops','Shared Read Blocks','Shared Hit Blocks','Heap Fetches','Hash Batches','Peak Memory Usage','Temp Read Blocks','Temp Written Blocks','Workers Launched'] if k in x}})
  for c in x.get('Plans',[]):f(c,d+1)
 f(r['plan_json']['Plan']);(p/('b2_diagnostic'+str(n)+'_nodes.json')).write_text(json.dumps(rows,indent=2));harness.log('tpch_q5','B2连接器诊断'+str(n)+'：'+json.dumps(rows[0]))
