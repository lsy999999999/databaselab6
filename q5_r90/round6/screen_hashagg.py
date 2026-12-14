import pathlib,sys,json,csv,io,time
from decimal import Decimal
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
q=(root/'round3/double_initarray.sql').read_text();records=[]
for i,(name,settings) in enumerate([('baseline',{}),('hashagg',{'enable_sort':'off'}),('hashagg',{'enable_sort':'off'}),('baseline',{})],1):
 s,_,_=sql("SELECT json_object_agg(name,current_setting(name)) FROM pg_settings WHERE name IN ('shared_buffers','work_mem','jit','max_parallel_workers_per_gather','enable_sort')")
 env=json.loads(s);assert env['shared_buffers']=='24MB',env
 s,wall,_=sql('EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON) '+q,{'statement_timeout':'30000',**settings});d=json.loads(s);(out/f'screen_{i}_{name}.json').write_text(json.dumps(d,indent=2))
 rec={'order':i,'name':name,'execution_ms':d[0]['Execution Time'],'environment':env,'session_overrides':settings};records.append(rec);(out/'hashagg_screen_summary.json').write_text(json.dumps(records,indent=2));print(json.dumps(rec),flush=True)
s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)',{'enable_sort':'off','statement_timeout':'30000'})
parse=lambda s:[(x['n_name'].strip(),Decimal(x['revenue'])) for x in csv.DictReader(io.StringIO(s))]
assert parse(s)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(out/'hashagg_screen_equivalence.json').write_text(json.dumps({'passed':True,'exact_decimal':True,'rows':5,'wall_seconds':wall},indent=2));print('Exact Decimal check passed',flush=True)
