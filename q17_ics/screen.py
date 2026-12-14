import pathlib,sys,json,statistics
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import exact,log;from experiment import sql
out=ROOT/'screen';out.mkdir(exist_ok=False)
cases=['window','aggregate','lateral_window','lateral_sum','lateral_twopass','array_record','array_batch','window']
res=[]
for j,name in enumerate(cases):
 q=(ROOT/(name+'.sql')).read_text();rec={'name':name,'sequence':j+1,'runs':[]};res.append(rec)
 for i in range(4):
  try:
   s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,VERBOSE,SETTINGS,FORMAT JSON) '+q,{'statement_timeout':'20000'});d=json.loads(s);(out/f'{j+1}_{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));rec['runs'].append({'execution_ms':d[0]['Execution Time'],'wall_seconds':wall})
  except Exception as e:rec['error']=str(e);break
 if len(rec['runs'])==4:
  rec['warm_median_ms']=statistics.median(x['execution_ms'] for x in rec['runs'][1:]);s,wall=exact(q,{'statement_timeout':'20000'});(out/f'{j+1}_{name}_result.csv').write_text(s+'\n');rec['exact_decimal']=True
 (out/'summary.json').write_text(json.dumps(res,indent=2));log('SQL筛选：'+json.dumps(rec,ensure_ascii=False))
