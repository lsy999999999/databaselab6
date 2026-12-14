import pathlib,sys,json,subprocess
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import log;from experiment import sql
out=ROOT/'diagnostics';out.mkdir(exist_ok=False)
q="""WITH lines AS MATERIALIZED (
 SELECT l.l_partkey,l.l_quantity,l.l_extendedprice,l.ctid AS row_tid
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
)
SELECT json_build_object('rows',count(*),'parts',count(DISTINCT l_partkey),
 'distinct_heap_blocks',count(DISTINCT split_part(trim(both '()' from row_tid::text),',',1)::bigint),
 'quantity_min',min(l_quantity),'quantity_max',max(l_quantity),
 'fractional_quantity_rows',count(*) FILTER(WHERE l_quantity<>trunc(l_quantity)),
 'nan_quantity_rows',count(*) FILTER(WHERE l_quantity='NaN'::numeric),
 'price_min',min(l_extendedprice),'price_max',max(l_extendedprice),
 'part_count_distribution',(SELECT json_build_object('min',min(n),'max',max(n),'avg',avg(n)) FROM (SELECT count(*) n FROM lines GROUP BY l_partkey)x)) FROM lines;"""
s,_,_=sql(q);(out/'selected_data.json').write_text(json.dumps(json.loads(s),indent=2));log('实际目标数据分布：'+s)
q="""SELECT json_build_object('sizes',(SELECT json_agg(row_to_json(x)) FROM (SELECT relname,pg_relation_size(oid) bytes FROM pg_class WHERE relname IN ('lineitem','part','dbqo_baseline_lineitem_partkey_idx','idx_2024201568_q17_part_filter'))x),
'correlation',(SELECT json_agg(row_to_json(x)) FROM (SELECT tablename,attname,correlation,n_distinct FROM pg_stats WHERE schemaname='public' AND ((tablename='lineitem' AND attname IN('l_partkey','l_orderkey','l_quantity')) OR (tablename='part' AND attname='p_partkey')))x),
'columns',(SELECT json_agg(row_to_json(x)) FROM (SELECT column_name,data_type,numeric_precision,numeric_scale,is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name='lineitem' AND column_name IN('l_quantity','l_extendedprice'))x));"""
s,_,_=sql(q);(out/'layout.json').write_text(json.dumps(json.loads(s),indent=2))
def snapshot():
 s=subprocess.check_output(['docker','exec','dbqo-pg-2024201568','sh','-c','cat /sys/fs/cgroup/io.stat /sys/fs/cgroup/cpu.stat /sys/fs/cgroup/memory.stat'],text=True);d={'raw':s,'io':{},'counters':{}}
 for line in s.splitlines():
  x=line.split()
  if ':' in x[0]:d['io'][x[0]]={k:int(v) for k,v in [a.split('=') for a in x[1:]]}
  elif len(x)==2:d['counters'][x[0]]=int(x[1])
 return d
q=(ROOT.parent/'q17/final.sql').read_text();res=[]
for i in range(4):
 before=snapshot();s,wall,_=sql('EXPLAIN (ANALYZE,BUFFERS,VERBOSE,SETTINGS,FORMAT JSON) '+q);after=snapshot();p=json.loads(s);(out/f'baseline_{i+1}.plan.json').write_text(json.dumps(p,indent=2));top=p[0]['Plan']
 item={'run':i+1,'execution_ms':p[0]['Execution Time'],'wall_seconds':wall,'buffers':{k:v for k,v in top.items() if 'Blocks' in k},'cpu_delta':{k:after['counters'][k]-before['counters'].get(k,0) for k in ['usage_usec','user_usec','system_usec']},'io_delta':{dev:{k:v-before['io'].get(dev,{}).get(k,0) for k,v in values.items()} for dev,values in after['io'].items()},'before':before,'after':after};res.append(item);(out/'summary.json').write_text(json.dumps(res,indent=2));log('基线诊断：'+json.dumps({k:v for k,v in item.items() if k not in ['before','after']},ensure_ascii=False))
