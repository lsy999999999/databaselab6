import pathlib,sys,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from experiment import sql,measure
base=(root/'round2/group_nationkey.sql').read_text()
sup='(SELECT sp.s_suppkey,sp.s_nationkey FROM supplier sp JOIN nation sn ON sn.n_nationkey=sp.s_nationkey JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name=\'ASIA\')'
(root/'round3/supplier_explicit.sql').write_text(base.replace('JOIN supplier s ON','JOIN '+sup+' s ON'))
cases=[('supplier_distinct',{}),('supplier_group',{}),('supplier_explicit_collapse1',{'join_collapse_limit':'1','from_collapse_limit':'1'})]
for name,settings in cases:
 source=root/f'round3/{name if not name.endswith("collapse1") else "supplier_explicit"}.sql'
 settings['statement_timeout']='45000'
 plan,_,_=sql('EXPLAIN '+source.read_text(),settings)
 (root/f'round3/{name}.plan.txt').write_text(plan)
 print(name,plan,flush=True)
 try:measure('r3_'+name,source,settings,1)
 except Exception as e:print(str(e),flush=True)
 m=json.loads((root/f'runs/r3_{name}/metadata.json').read_text())
 with (root/'round3/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：后续 {m.get('warm_median_ms','失败/超时')} ms；设置{settings}。\n")
