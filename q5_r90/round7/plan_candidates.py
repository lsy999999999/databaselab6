import pathlib,sys,json
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
base=(root/'round3/double_initarray.sql').read_text();(out/'START_BEST.json').write_text((root/'LATEST_BEST.json').read_text())
(out/'PROGRESS.md').write_text('# Q5 第七轮：减少排序去重与最终参数组合\n\n保留第19轮92.67，16MiB。先看等价SQL的计划，再顺序测量、精确验证和按规则正式提交。\n')
qs={'baseline':base,
 'lower_bound':base.replace(' AND k.l_orderkey <= o.o_orderkey',''),
 'upper_bound':base.replace('k.l_orderkey >= o.o_orderkey AND ',''),
 'no_bounds':base.replace('    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey\n',''),
 'one_initarray':base.replace("ARRAY(\n      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey\n      WHERE cr.r_name='ASIA'\n    )",'(SELECT keys FROM asia)').replace("ARRAY(\n      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey\n      WHERE sr.r_name='ASIA'\n    )",'(SELECT keys FROM asia)')}
qs['one_initarray']="WITH asia AS MATERIALIZED (SELECT ARRAY(SELECT n.n_nationkey FROM nation n JOIN region r ON r.r_regionkey=n.n_regionkey WHERE r.r_name='ASIA') AS keys)\n"+qs['one_initarray']
# Group only qualifying keys before fetching money; no MATERIALIZED boundary.
start=base.index('  FROM customer');end=base.index('  GROUP BY')
source=base[start:end].replace('  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey\n','')
qs['dedup_keys']=('SELECT n.n_name, SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue\nFROM (\n SELECT DISTINCT c.c_nationkey,k.l_orderkey,k.l_suppkey\n'+source+'\n) p\nJOIN lineitem li ON li.l_orderkey=p.l_orderkey AND li.l_suppkey=p.l_suppkey\nJOIN nation n ON n.n_nationkey=p.c_nationkey\nGROUP BY n.n_name ORDER BY revenue DESC;\n')
qs['dedup_keys_group']=qs['dedup_keys'].replace('SELECT DISTINCT c.c_nationkey','SELECT c.c_nationkey').replace('\n) p','\n GROUP BY c.c_nationkey,k.l_orderkey,k.l_suppkey\n) p')
qs['direct_filtered']=base.replace('  JOIN lineitem k ON k.l_orderkey = o.o_orderkey','  JOIN lineitem li ON li.l_orderkey = o.o_orderkey').replace('k.l_orderkey','li.l_orderkey').replace('s.s_suppkey = k.l_suppkey','s.s_suppkey = li.l_suppkey').replace('  JOIN lineitem li ON li.l_orderkey = li.l_orderkey AND li.l_suppkey = k.l_suppkey\n','')
qs['direct_filtered']=qs['direct_filtered'].replace('MAX(li.l_extendedprice * (1 - li.l_discount))','(li.l_extendedprice * (1 - li.l_discount))').replace('  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber\n','')
# Filter each order once and fetch only its distinct matching supplier keys, preserving parallel outer orders.
ss="""JOIN LATERAL (
 SELECT k.l_suppkey
 FROM lineitem k JOIN supplier s ON s.s_suppkey=k.l_suppkey AND s.s_nationkey=c.c_nationkey
 WHERE k.l_orderkey=o.o_orderkey
 AND s.s_nationkey = ANY (ARRAY(SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name='ASIA'))
 GROUP BY k.l_suppkey
) hit ON true
JOIN lineitem li ON li.l_orderkey=o.o_orderkey AND li.l_suppkey=hit.l_suppkey"""
body=base[base.index('  FROM customer'):base.index('  WHERE')]
a=body.index('  JOIN lineitem k')
q=base.replace(body,body[:a]+'  '+ss+'\n').replace("    AND s.s_nationkey = ANY (ARRAY(\n      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey\n      WHERE sr.r_name='ASIA'\n    ))\n",'')
qs['per_order_keys']=q.replace('MAX(li.l_extendedprice * (1 - li.l_discount))','(li.l_extendedprice * (1 - li.l_discount))').replace('  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber\n','')
summary={}
for name,q in qs.items():
 (out/(name+'.sql')).write_text(q)
 try:
  s,_,_=sql('EXPLAIN (VERBOSE, SETTINGS, FORMAT JSON) '+q,{'statement_timeout':'20000'});d=json.loads(s);(out/(name+'.plan.json')).write_text(json.dumps(d,indent=2))
  nodes=[]
  def walk(n):
   nodes.append({k:n[k] for k in ['Node Type','Strategy','Join Type','Relation Name','Alias','Index Name','Parallel Aware','Plan Rows','Plan Width','Total Cost','Workers Planned'] if k in n})
   for x in n.get('Plans',[]):walk(x)
  walk(d[0]['Plan']);summary[name]=nodes
  print(name,json.dumps(nodes),flush=True)
 except Exception as e:summary[name]={'error':str(e)};print(name,str(e),flush=True)
 (out/'plan_summary.json').write_text(json.dumps(summary,indent=2))
