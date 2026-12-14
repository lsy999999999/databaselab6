import pathlib,sys,json
LAB=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(LAB/'remaining'));from experiment import sql
R=LAB/'q9';gold=(R/'original.sql').read_text().strip().rstrip(';')
defs="""part(p_partkey,p_name) AS (VALUES(1,'bright green'),(2,'red'),(3,'green grey')),
supplier(s_suppkey,s_nationkey) AS (VALUES(10,1),(20,2),(30,3)),
nation(n_nationkey,n_name) AS (VALUES(1,'SAME'),(2,'SAME'),(3,'OTHER')),
orders(o_orderkey,o_orderdate) AS (VALUES(100,DATE '1994-01-01'),(200,DATE '1995-12-31'),(300,DATE '1994-06-01')),
partsupp(ps_partkey,ps_suppkey,ps_supplycost) AS (VALUES(1,10,3.00::numeric(15,2)),(1,20,4.00),(2,30,1.00),(3,30,2.00)),
lineitem(l_orderkey,l_linenumber,l_partkey,l_suppkey,l_quantity,l_extendedprice,l_discount) AS (VALUES
 (100,1,1,10,2.00::numeric(15,2),10.00::numeric(15,2),0.10::numeric(15,2)),
 (100,2,1,10,3.00,20.00,0.20),(200,1,1,20,-1.00,30.00,1.25),
 (300,1,2,30,1.00,99.00,0),(300,2,3,30,1.00,40.00,0.15),
 (300,3,3,10,1.00,999.00,0),(999,1,1,10,1.00,999.00,0))"""
res=[]
for case,d in [('duplicate_lines_country_names_missing_pairs',defs),('empty',defs.replace("'bright green'","'blue'").replace("'green grey'","'black'")),('nan_price',defs.replace('10.00::numeric(15,2)',"'NaN'::numeric(15,2)"))]:
 for name in ['late_nation','early_partsupp']:
  q=(R/(name+'.sql')).read_text().strip().rstrip(';');s,_,_=sql('WITH '+d+',g AS ('+gold+'),c AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM g EXCEPT ALL SELECT * FROM c) UNION ALL (SELECT * FROM c EXCEPT ALL SELECT * FROM g));');assert s=='t',(case,name,s);res.append({'case':case,'candidate':name,'passed':True})
(R/'boundary_checks.json').write_text(json.dumps(res,indent=2));print('Q9 semantic checks passed',len(res))
