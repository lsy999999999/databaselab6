import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from experiment import sql
orig=(ROOT.parent/'q17/original.sql').read_text().strip().rstrip(';')
base="""part(p_partkey,p_brand,p_container) AS (VALUES(1,'Brand#23','MED BOX'),(2,'Brand#23','MED BOX'),(3,'Other','MED BOX'),(4,'Brand#23','MED BOX'),(-5,'Brand#23','MED BOX')),
lineitem(l_orderkey,l_linenumber,l_partkey,l_quantity,l_extendedprice) AS (VALUES
(10,1,1,1.00::numeric(15,2),10.00::numeric(15,2)),(11,1,1,9.00,100.00),
(12,1,2,1.00,20.00),(13,1,2,10.00,200.00),(14,1,2,20.00,300.00),(15,1,2,1.00,30.00),
(16,1,3,0.00,999.00),(17,1,-5,0.00,5.00),(18,1,-5,1.00,7.00),(19,1,-5,20.00,-10.00))"""
cases={'duplicates_strict_cutoff_empty_part_negative_key':base,
 'nan_quantity':base.replace('(19,1,-5,20.00,-10.00)',"(19,1,-5,'NaN'::numeric,-10.00)"),
 'nan_price':base.replace('(12,1,2,1.00,20.00)',"(12,1,2,1.00,'NaN'::numeric)"),
 'empty_qualifying':base.replace("'Brand#23'","'OtherBrand'")}
names=['window','lateral_window','lateral_sum','lateral_twopass','array_record','group_array_record','group_array_inline','means_lateral','batch_window','batch_aggregate']
results=[]
for case,defs in cases.items():
 for name in names:
  q=(ROOT/(name+'.sql')).read_text().strip().rstrip(';')
  test='WITH '+defs+', gold AS ('+orig+'),candidate AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM candidate) UNION ALL (SELECT * FROM candidate EXCEPT ALL SELECT * FROM gold));'
  s,_,_=sql(test);assert s=='t',(case,name,s);results.append({'case':case,'candidate':name,'passed':True})
(ROOT/'semantic_boundary_checks_with_batch.json').write_text(json.dumps(results,indent=2));print('Read-only semantic boundary checks passed:',len(results),flush=True)
