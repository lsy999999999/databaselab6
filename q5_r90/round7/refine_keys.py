import pathlib,sys,json
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
base=(out/'dedup_keys.sql').read_text();sub=base[base.index('FROM (\n')+len('FROM (\n'):base.index('\n) p\n')]
q='''SELECT n.n_name,SUM(t.revenue) AS revenue
FROM (
 SELECT p.c_nationkey,SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue
 FROM (
'''+sub+'''
 ) p
 JOIN lineitem li ON li.l_orderkey=p.l_orderkey AND li.l_suppkey=p.l_suppkey
 GROUP BY p.c_nationkey
) t
JOIN nation n ON n.n_nationkey=t.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
'''
qs={'dedup_keys_nation':q,'dedup_keys_ordered':q.replace('\n ) p','\n ORDER BY k.l_orderkey,k.l_suppkey,c.c_nationkey\n ) p')}
qs['dedup_keys_nation_group']=q.replace('SELECT DISTINCT c.c_nationkey','SELECT c.c_nationkey').replace('\n ) p','\n GROUP BY c.c_nationkey,k.l_orderkey,k.l_suppkey\n ) p')
for name,q in qs.items():
 (out/(name+'.sql')).write_text(q);s,_,_=sql('EXPLAIN (VERBOSE,SETTINGS,FORMAT JSON) '+q);d=json.loads(s);(out/(name+'.plan.json')).write_text(json.dumps(d,indent=2))
 print(name,flush=True)
 def walk(n,k=0):
  print(' '*k,n['Node Type'],n.get('Strategy',''),n.get('Plan Rows'),n.get('Plan Width'),n.get('Sort Key'),n.get('Index Name',''),flush=True)
  for x in n.get('Plans',[]):walk(x,k+1)
 walk(d[0]['Plan'])
