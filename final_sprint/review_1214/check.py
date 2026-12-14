import ast, json, re, sys
from pathlib import Path
D=Path(__file__).resolve().parent
LAB=D.parents[1]
sys.path.insert(0,str(LAB/'remaining'))
from experiment import sql
# Read literal fixture definitions without launching historical scripts.
def assignment(path,name):
    return next(ast.literal_eval(n.value) for n in ast.parse(path.read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
tests=[]
for tag in ['q17','q21','q5']:
    basepath={'q17':'q17_ics/check_semantics.py','q21':'q21/check_candidates_v2.py','q5':'q5_r90/round7/check_semantics.py'}[tag]
    base=assignment(LAB/basepath,dict(q17='base',q21='defs',q5='ctes')[tag])
    cases={'standard':base}
    if tag=='q17':
        keys=[-2147483648,499999,500000,999999,1000000,1499999,1500000,2147483647]
        parts=','.join(f"({k},'Brand#23','MED BOX')" for k in keys)
        lines=','.join(f'({i*2+j},1,{k},{qty}::numeric,{i+j}::numeric)' for i,k in enumerate(keys) for j,qty in enumerate([1,20]))
        cases.update(endpoints='part(p_partkey,p_brand,p_container) AS (VALUES '+parts+'),lineitem(l_orderkey,l_linenumber,l_partkey,l_quantity,l_extendedprice) AS (VALUES '+lines+')',empty=base.replace('Brand#23','Other'),nullqty=base.replace('(19,1,-5,20.00,-10.00)','(19,1,-5,NULL::numeric,-10.00)'),nanqty=base.replace('(19,1,-5,20.00,-10.00)',"(19,1,-5,'NaN'::numeric,-10.00)"))
    elif tag=='q21':
        cases.update(empty=base.replace('SAUDI ARABIA','OTHER2'),unfinished=base.replace("'F'","'O'"),nullsupplier=base[:-1]+",(1,NULL,DATE '2000-01-02',DATE '2000-01-01'))")
    else:
        cases.update(empty=base.replace("(0,'ASIA')","(0,'OTHER')"),nullprice=base.replace('100::numeric(15,2)','NULL::numeric(15,2)'),nulldiscount=base.replace('0.10::numeric(15,2)','NULL::numeric(15,2)'),nan=base.replace('(600,1,11,30,1.25)',"(600,1,11,'NaN'::numeric,1.25)"))
    assert len(set(cases.values()))==len(cases)
    gold=(LAB/tag/'original.sql').read_text().strip().rstrip(';')
    for f in sorted(D.glob(tag+'_*.sql')):
        candidate=f.read_text().strip().rstrip(';')
        for case,defs in cases.items():
            tests.append((f.name,case,f'WITH {defs}, gold AS ({gold}), candidate AS ({candidate}) SELECT NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM candidate) UNION ALL (SELECT * FROM candidate EXCEPT ALL SELECT * FROM gold));'))
results=sql('BEGIN READ ONLY;\n'+'\n'.join(t[2] for t in tests)+'\nROLLBACK;')[0].splitlines()
assert len(tests)==len(results)
report=[dict(query=f,fixture=c,passed=r=='t') for (f,c,_),r in zip(tests,results)]
(D/'checks.json').write_text(json.dumps(report,indent=2))
print(len(tests),[r for r in report if not r['passed']])
assert all(r['passed'] for r in report)
