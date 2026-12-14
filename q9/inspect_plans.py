import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'remaining'))
from experiment import sql
R=pathlib.Path(__file__).resolve().parent
for name in ['original','late_nation','early_partsupp']:
 s,_,_=sql('EXPLAIN (VERBOSE, SETTINGS, FORMAT JSON) '+(R/(name+'.sql')).read_text())
 (R/(name+'_v2_estimated.plan.json')).write_text(s)
 def walk(n,d=0):
  print(' '*d,n['Node Type'],n.get('Relation Name',''),n.get('Index Name',''),n.get('Plan Rows'),n.get('Total Cost'),n.get('Join Type',''),n.get('Index Cond',''))
  for p in n.get('Plans',[]):walk(p,d+1)
 print(name);walk(json.loads(s)[0]['Plan'])
