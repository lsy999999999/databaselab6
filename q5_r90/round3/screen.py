import pathlib,sys,json,csv,io
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from experiment import sql,measure
for name in ['best_start','supplier_barrier','supplier_semifilter','supplier_semibarrier','best_end']:
 source=root/'round2/group_nationkey.sql' if name.startswith('best') else root/f'round3/{name}.sql'
 settings={'statement_timeout':'45000'}
 plan,_,_=sql('EXPLAIN '+source.read_text(),settings)
 (root/f'round3/{name}.plan.txt').write_text(plan)
 print(name,plan,flush=True)
 try:measure('r3_'+name,source,settings,1)
 except Exception as e:print(str(e),flush=True)
 m=json.loads((root/f'runs/r3_{name}/metadata.json').read_text())
 with (root/'round3/PROGRESS.md').open('a') as f:f.write(f"\n- {name}：后续 {m.get('warm_median_ms','失败/超时')} ms；计划及全部运行保存。\n")
