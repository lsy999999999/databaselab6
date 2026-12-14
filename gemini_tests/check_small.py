import ast,json
import harness
R=harness.ROOT;L=harness.LAB
out=[]
def value(path,key):
 t=ast.parse(path.read_text());return next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==key for x in n.targets))
def check(tag,defs,cases,names,gold):
 for cn,d in cases:
  for name in names:
   q=(R/tag/(name+'.sql')).read_text().strip().rstrip(';')
   s,_,_=harness.sql('WITH '+d+',g AS ('+gold+'),c AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM g EXCEPT ALL SELECT * FROM c) UNION ALL (SELECT * FROM c EXCEPT ALL SELECT * FROM g));');assert s=='t',(tag,cn,name,s);out.append({'query':tag,'case':cn,'candidate':name,'passed':True})
 if out:(R/tag/'semantic_checks.json').write_text(json.dumps([x for x in out if x['query']==tag],indent=2))
# Called only after candidate files are prepared. Uses independent VALUES tables, not SF10 timings.
d=value(L/'q17_ics/check_semantics.py','base')
check('q17',d,[('duplicates_threshold_empty_negative',d),('nan_quantity',d.replace('(19,1,-5,20.00,-10.00)',"(19,1,-5,'NaN'::numeric,-10.00)")),('nan_price',d.replace('(12,1,2,1.00,20.00)',"(12,1,2,1.00,'NaN'::numeric)")),('empty',d.replace('Brand#23','OTHER'))],['lateral_sum','array_sum'],(L/'q17/original.sql').read_text().strip().rstrip(';'))
d=value(L/'q5_r90/round7/check_semantics.py','ctes')
check('q5',d,[('duplicate_supplier_names_boundaries',d),('nan_price',d.replace('(600,1,11,30,1.25)',"(600,1,11,'NaN'::numeric,1.25)")),('empty',d.replace("(0,'ASIA')","(0,'OTHER')"))],['b1','b2'],(L/'q5/original.sql').read_text().strip().rstrip(';'))
print('Independent boundary checks passed',len(out))
