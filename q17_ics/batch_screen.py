import pathlib,sys,json,statistics
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import exact,log;from experiment import sql
out=ROOT/'batch_screen';out.mkdir(exist_ok=False);res=[]
cases=[('control_window','window',{'max_parallel_workers_per_gather':'0'}),('batch_window_serial','batch_window',{'max_parallel_workers_per_gather':'0'}),('batch_aggregate_serial','batch_aggregate',{'max_parallel_workers_per_gather':'0'}),('batch_aggregate_bitmap','batch_aggregate',{'max_parallel_workers_per_gather':'0','enable_indexscan':'off','enable_indexonlyscan':'off'}),('batch_window_bitmap','batch_window',{'max_parallel_workers_per_gather':'1','enable_indexscan':'off','enable_indexonlyscan':'off'}),('control_window_end','window',{'max_parallel_workers_per_gather':'0'})]
for name,file,settings in cases:
 q=(ROOT/(file+'.sql')).read_text();rec={'name':name,'sql':file+'.sql','settings':settings,'runs':[]};res.append(rec)
 for i in range(4):
  s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,VERBOSE,SETTINGS,FORMAT JSON) '+q,{'statement_timeout':'20000',**settings});d=json.loads(s);(out/f'{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));p=d[0]['Plan'];rec['runs'].append({'execution_ms':d[0]['Execution Time'],'shared_read_blocks':p['Shared Read Blocks'],'shared_hit_blocks':p['Shared Hit Blocks'],'temp_read_blocks':p['Temp Read Blocks'],'temp_written_blocks':p['Temp Written Blocks']})
 rec['warm_median_ms']=statistics.median(x['execution_ms'] for x in rec['runs'][1:]);s,wall=exact(q,settings);(out/f'{name}_result.csv').write_text(s+'\n');rec['exact_decimal']=True;(out/'summary.json').write_text(json.dumps(res,indent=2));log('批次/访问顺序对照：'+json.dumps(rec,ensure_ascii=False))
