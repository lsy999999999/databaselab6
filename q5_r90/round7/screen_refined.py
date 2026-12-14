import pathlib,sys,json,csv,io
from decimal import Decimal
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
cases=[('baseline_control1','baseline',{}),('keys_nation','dedup_keys_nation',{}),('keys_ordered','dedup_keys_ordered',{}),('keys_nation_group','dedup_keys_nation_group',{}),('keys_nation_work8','dedup_keys_nation',{'work_mem':'8MB'}),('baseline_control2','baseline',{}),('keys_nation_confirm','dedup_keys_nation',{})]
res=[]
for name,file,settings in cases:
 q=(out/(file+'.sql')).read_text();rec={'name':name,'sql':file+'.sql','settings':settings,'runs':[]};res.append(rec)
 for i in range(2):
  try:
   s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,SETTINGS,FORMAT JSON) '+q,{'statement_timeout':'30000',**settings});d=json.loads(s);(out/f'{name}_{i+1}.plan.json').write_text(json.dumps(d,indent=2));rec['runs'].append({'execution_ms':d[0]['Execution Time'],'wall_seconds':wall})
  except Exception as e:rec['runs'].append({'error':str(e)});break
  print(name,i+1,rec['runs'][-1],flush=True);(out/'refined_summary.json').write_text(json.dumps(res,indent=2))
 if not any('error' in x for x in rec['runs']):
  s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)',{'statement_timeout':'30000',**settings})
  parse=lambda s:[(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
  assert parse(s)==parse((root.parent/'q5/final_candidate_result.csv').read_text());rec['exact_decimal']=True;(out/f'{name}_result.csv').write_text(s+'\n')
 (out/'refined_summary.json').write_text(json.dumps(res,indent=2))
