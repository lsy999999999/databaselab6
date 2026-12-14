import harness,json
p=harness.ROOT/'q9'
for n in [1,2]:
 r=harness.local_action('gem_q9_int1g_diag'+str(n),'/api/v1/analyze',{'query_id':'tpch_q9','sql':(p/'integer_year.sql').read_text()})
 (p/('diagnostic'+str(n)+'.json')).write_text(json.dumps(r,indent=2))
 pl=r['plan_json']['Plan'];summary={k:pl.get(k) for k in ['Actual Rows','Shared Hit Blocks','Shared Read Blocks','Temp Read Blocks','Temp Written Blocks']};summary['source']='local-runner';summary['not_official_performance_comparison']=True
 (p/('diagnostic'+str(n)+'_summary.json')).write_text(json.dumps(summary,indent=2));harness.log('tpch_q9','1GB连接器诊断'+str(n)+'：'+json.dumps(summary))
