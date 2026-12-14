import pathlib,sys,json
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from experiment import sql
orig=(root.parent/'q5/original.sql').read_text().strip().rstrip(';')
queries=['dedup_keys','dedup_keys_group','dedup_keys_nation','dedup_keys_ordered','dedup_keys_nation_group','one_initarray','exact_line','exact_line_pk']
ctes="""region(r_regionkey,r_name) AS (VALUES(0,'ASIA'),(1,'EUROPE')),
nation(n_nationkey,n_name,n_regionkey) AS (VALUES(1,'SAME',0),(2,'SAME',0),(3,'EUROPE',1)),
customer(c_custkey,c_nationkey) AS (VALUES(1,1),(2,2),(3,3)),
supplier(s_suppkey,s_nationkey) AS (VALUES(10,1),(11,1),(20,2),(30,3)),
orders(o_orderkey,o_custkey,o_orderdate) AS (VALUES(100,1,DATE '1994-01-01'),(200,2,DATE '1994-12-31'),(300,3,DATE '1994-05-01'),(400,1,DATE '1993-12-31'),(500,1,DATE '1995-01-01'),(600,1,DATE '1994-03-01')),
lineitem(l_orderkey,l_linenumber,l_suppkey,l_extendedprice,l_discount) AS (VALUES
 (100,1,10,100::numeric(15,2),0.10::numeric(15,2)),(100,2,10,200,0.20),(100,3,20,999,0),
 (200,1,20,-10,1),(200,2,11,999,0),(300,1,30,999,0),(400,1,10,999,0),(500,1,10,999,0),(600,1,11,30,1.25))"""
cases={'duplicate_supplier_and_names_boundaries':ctes,
 'nan_price':ctes.replace('(600,1,11,30,1.25)',"(600,1,11,'NaN'::numeric,1.25)"),
 'empty_qualifying':ctes.replace("(0,'ASIA')","(0,'OTHER')")}
results=[]
for case,defs in cases.items():
 for name in queries:
  q=(out/(name+'.sql')).read_text().strip().rstrip(';')
  if q.startswith('WITH '):continue
  test='WITH '+defs+', original_result AS ('+orig+'),candidate_result AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM original_result EXCEPT ALL SELECT * FROM candidate_result) UNION ALL (SELECT * FROM candidate_result EXCEPT ALL SELECT * FROM original_result));'
  s,_,_=sql(test);assert s=='t',(case,name,s);results.append({'case':case,'candidate':name,'passed':True})
(out/'semantic_boundary_checks_with_pk.json').write_text(json.dumps(results,indent=2));print('Semantic edge cases passed:',len(results),flush=True)
