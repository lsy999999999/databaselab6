import pathlib,sys,json,statistics
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import prepare,exact,log;from experiment import sql
out=ROOT/'cache_trials';out.mkdir(exist_ok=False);res=[]
base=(ROOT/'baseline.conf').read_text();query=(ROOT/'lateral_window.sql').read_text()
for mb in [1024,768,512,256,1024]:
 name=f'cache{mb}_{len(res)+1}';conf=base.replace('shared_buffers = 1GB',f'shared_buffers = {mb}MB' if mb!=1024 else 'shared_buffers = 1GB');path=ROOT/f'{name}.conf';path.write_text(conf);prepare(name+'_activate',path)
 rec={'name':name,'cache_mb':mb,'sql':'lateral_window.sql','config':path.name,'runs':[]};res.append(rec)
 for i in range(4):
  s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,SETTINGS,FORMAT JSON) '+query,{'statement_timeout':'30000'});d=json.loads(s);(out/f'{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));p=d[0]['Plan'];rec['runs'].append({'execution_ms':d[0]['Execution Time'],'shared_read_blocks':p['Shared Read Blocks'],'shared_hit_blocks':p['Shared Hit Blocks'],'temp_read_blocks':p['Temp Read Blocks'],'temp_written_blocks':p['Temp Written Blocks']})
 rec['warm_median_ms']=statistics.median(x['execution_ms'] for x in rec['runs'][1:]);s,wall=exact(query);(out/f'{name}_result.csv').write_text(s+'\n');rec['exact_decimal']=True;(out/'summary.json').write_text(json.dumps(res,indent=2));log('缓存工作集对照：'+json.dumps(rec,ensure_ascii=False))
