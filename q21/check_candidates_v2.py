import pathlib,sys,json
LAB=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(LAB/'remaining'));from experiment import sql
ROOT=LAB/'q21';plans=[]
for name in ['original','supplier_counts','lateral_stats']:
 s,_,_=sql('EXPLAIN (VERBOSE,SETTINGS,FORMAT JSON) '+(ROOT/(name+'.sql')).read_text());p=json.loads(s);(ROOT/(name+'_estimated.plan.json')).write_text(json.dumps(p,indent=2));nodes=[]
 def walk(n,k=0):
  nodes.append({'depth':k,**{x:n[x] for x in ['Node Type','Join Type','Strategy','Partial Mode','Relation Name','Alias','Index Name','Plan Rows','Parallel Aware','Workers Planned'] if x in n}})
  for c in n.get('Plans',[]):walk(c,k+1)
 walk(p[0]['Plan']);plans.append({'name':name,'nodes':nodes});print(name,nodes,flush=True)
(ROOT/'plan_summary.json').write_text(json.dumps(plans,indent=2))
defs="""nation(n_nationkey,n_name) AS (VALUES(1,'SAUDI ARABIA'),(2,'OTHER')),
supplier(s_suppkey,s_name,s_nationkey) AS (VALUES(10,'A',1),(11,'A',1),(20,'B',2),(30,'C',1)),
orders(o_orderkey,o_orderstatus) AS (VALUES(1,'F'),(2,'F'),(3,'F'),(4,'F'),(5,'O'),(6,'F'),(7,'F'),(8,'F')),
lineitem(l_orderkey,l_suppkey,l_receiptdate,l_commitdate) AS (VALUES
 (1,10,DATE '2000-01-02',DATE '2000-01-01'),(1,20,DATE '2000-01-01',DATE '2000-01-01'),
 (2,10,DATE '2000-01-02',DATE '2000-01-01'),(2,10,DATE '2000-01-03',DATE '2000-01-01'),(2,20,DATE '2000-01-01',DATE '2000-01-01'),
 (3,10,DATE '2000-01-02',DATE '2000-01-01'),(3,20,DATE '2000-01-02',DATE '2000-01-01'),
 (4,10,DATE '2000-01-02',DATE '2000-01-01'),(4,10,DATE '2000-01-01',DATE '2000-01-01'),
 (5,10,DATE '2000-01-02',DATE '2000-01-01'),(5,20,DATE '2000-01-01',DATE '2000-01-01'),
 (6,11,DATE '2000-01-02',DATE '2000-01-01'),(6,20,DATE '2000-01-01',DATE '2000-01-01'),
 (7,30,DATE '2000-01-01',DATE '2000-01-01'),(7,20,DATE '2000-01-01',DATE '2000-01-01'),
 (8,20,DATE '2000-01-02',DATE '2000-01-01'),(8,30,DATE '2000-01-01',DATE '2000-01-01'))"""
res=[];gold=(ROOT/'original.sql').read_text().strip().rstrip(';')
for case,d in [('supplier_duplicates_and_names',defs),('no_saudi',defs.replace("'SAUDI ARABIA'","'OTHER2'")),('all_unfinished',defs.replace("'F'","'O'"))]:
 for name in ['supplier_counts','lateral_stats','key_counts_join']:
  q=(ROOT/(name+'.sql')).read_text().strip().rstrip(';');s,_,_=sql('WITH '+d+',g AS ('+gold+'),c AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM g EXCEPT ALL SELECT * FROM c) UNION ALL (SELECT * FROM c EXCEPT ALL SELECT * FROM g));');assert s=='t',(case,name,s);res.append({'case':case,'candidate':name,'passed':True})
(ROOT/'boundary_checks_v2.json').write_text(json.dumps(res,indent=2));print('Q21 semantic checks passed',len(res))
