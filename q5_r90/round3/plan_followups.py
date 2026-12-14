import pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from experiment import sql
cases=[('tuple',root/'round3/supplier_tuple_semijoin.sql',{}),('inline_collapse1',root/'round2/supplier_inline.sql',{'join_collapse_limit':'1','from_collapse_limit':'1'}),('inline_collapse16',root/'round2/supplier_inline.sql',{'join_collapse_limit':'16','from_collapse_limit':'16'}),('semifilter_collapse16',root/'round3/supplier_semifilter.sql',{'join_collapse_limit':'16','from_collapse_limit':'16'})]
for name,p,setting in cases:
 setting['statement_timeout']='45000'
 plan,_,_=sql('EXPLAIN '+p.read_text(),setting)
 (root/f'round3/{name}.plan.txt').write_text(plan)
 print(name,plan,flush=True)
