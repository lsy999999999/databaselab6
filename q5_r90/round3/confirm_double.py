import pathlib,sys,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from experiment import measure
for name,settings in [('double_confirm1',{}),('double_workers2',{'max_parallel_workers_per_gather':'2'})]:
 settings['statement_timeout']='45000'
 try:measure('r3_'+name,root/'round3/double_initarray.sql',settings,3)
 except Exception as e:print(name,str(e),flush=True)
 m=json.loads((root/f'runs/r3_{name}/metadata.json').read_text())
 with (root/'round3/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：后三次中位{m.get('warm_median_ms','超时/失败')}ms；设置{settings}。\n")
