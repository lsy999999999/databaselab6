import pathlib,sys,json,statistics
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import exact,log;from experiment import sql
out=ROOT/'parallel_screen';out.mkdir(exist_ok=False);res=[]
for name in ['window','lateral_window','lateral_sum','array_record','group_array_record','group_array_inline','means_lateral','window']:
 j=len(res)+1;q=(ROOT/(name+'.sql')).read_text();rec={'name':name,'sequence':j,'runs':[]};res.append(rec)
 for i in range(4):
  s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,VERBOSE,SETTINGS,FORMAT JSON) '+q,{'statement_timeout':'20000'});d=json.loads(s);(out/f'{j}_{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));rec['runs'].append({'execution_ms':d[0]['Execution Time'],'wall_seconds':wall})
 rec['warm_median_ms']=statistics.median(x['execution_ms'] for x in rec['runs'][1:]);s,wall=exact(q);(out/f'{j}_{name}_result.csv').write_text(s+'\n');rec['exact_decimal']=True;(out/'summary.json').write_text(json.dumps(res,indent=2));log('并行参数下SQL实测：'+json.dumps(rec,ensure_ascii=False))
