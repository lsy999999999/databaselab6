import sys,pathlib,json,csv,io
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from experiment import sql,measure
boundary="""WITH v(p,d) AS (VALUES (9999999999999.99::numeric(15,2),0.01::numeric(15,2)),(-9999999999999.99,0.99),(123.45,-0.25),(123.45,1.25),('NaN'::numeric,0.1),(123.45,'NaN'::numeric),(0,0),(100,1),(0.01,0.01)) SELECT bool_and((p*(1-d)) IS NOT DISTINCT FROM ((CASE WHEN d BETWEEN 0 AND 1 AND p <> 'NaN'::numeric THEN ((p*100)::bigint*(100-(d*100)::bigint))::numeric ELSE p*(1-d)*10000 END)/10000.0000)) FROM v;"""
s,_,_=sql(boundary);assert s=='t';(root/'round4/fixedpoint_boundary_check.json').write_text(json.dumps({'passed':True,'cases':9,'includes':['max/min numeric(15,2)','out-of-range discounts','NaN','zero','unit discounts']},indent=2))
gold=(root.parent/'q5/final_candidate_result.csv').read_text()
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
for name,source,settings in [('baseline_start',root/'round3/double_initarray.sql',{}),('fixedpoint_guarded',root/'round4/fixedpoint_guarded.sql',{}),('fixedpoint_split',root/'round4/fixedpoint_split.sql',{}),('private_hash',root/'round3/double_initarray.sql',{'enable_parallel_hash':'off'}),('baseline_end',root/'round3/double_initarray.sql',{})]:
 if 'fixedpoint' in name:
  s,wall,_=sql('COPY ('+source.read_text().strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
  assert parse(s)==parse(gold)
  (root/f'round4/{name}_result.csv').write_text(s+'\n')
  (root/f'round4/{name}_equivalence.json').write_text(json.dumps({'passed':True,'exact_decimal':True,'rows':5,'wall_seconds':wall},indent=2))
 settings['statement_timeout']='45000'
 try:measure('r4_'+name,source,settings,3)
 except Exception as e:print(name,str(e),flush=True)
 m=json.loads((root/f'runs/r4_{name}/metadata.json').read_text())
 with (root/'round4/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：后三次中位{m.get('warm_median_ms','失败/超时')}ms；设置{settings}；完整计划已保存。\n")
