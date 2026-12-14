import pathlib,sys,json,csv,io,datetime
from decimal import Decimal
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
base=(out/'baseline.sql').read_text();single=(out/'one_initarray.sql').read_text().replace('(SELECT keys FROM asia)','(SELECT keys FROM asia)::integer[]');(out/'one_initarray.sql').write_text(single)
# Candidates stay within current indexes and cache; settings are per-session only.
cases=[('baseline_start','baseline',{}),('dedup_keys','dedup_keys',{}),('dedup_keys_group','dedup_keys_group',{}),('one_initarray','one_initarray',{}),('work16','baseline',{'work_mem':'16MB'}),('work8','baseline',{'work_mem':'8MB'}),('work32','baseline',{'work_mem':'32MB'}),('baseline_end','baseline',{})]
summary=[]
for name,file,settings in cases:
 q=(out/(file+'.sql')).read_text();record={'name':name,'file':file+'.sql','settings':settings,'runs':[]};summary.append(record)
 for i in range(2):
  try:
   s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,SETTINGS,FORMAT JSON) '+q,{'statement_timeout':'30000',**settings});d=json.loads(s);(out/f'{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));record['runs'].append({'execution_ms':d[0]['Execution Time'],'wall_seconds':wall})
  except Exception as e:record['runs'].append({'error':str(e)});break
  (out/'screen_summary.json').write_text(json.dumps(summary,indent=2));print(name,i+1,record['runs'][-1],flush=True)
 if not any('error' in x for x in record['runs']):
  try:
   s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)',{'statement_timeout':'30000',**settings})
   parse=lambda s:[(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
   assert parse(s)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
   record['exact_decimal']=True;(out/(name+'_result.csv')).write_text(s+'\n')
  except Exception as e:record['equivalence_error']=str(e)
 (out/'screen_summary.json').write_text(json.dumps(summary,indent=2))
