import pathlib
ROOT=pathlib.Path(__file__).resolve().parent
q="""SELECT SUM(x.price)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.items) AS x(quantity numeric,price numeric)
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity;
"""
(ROOT/'array_record.sql').write_text(q)
for kind,src in [('twopass',(ROOT/'lateral_twopass.sql').read_text()),('arrayrecord',q)]:
 for count in [2,4]:
  branches=[]
  for k in range(count):
   predicate=f'mod(mod(p.p_partkey,{count})+{count},{count}) = {k}'
   branch=src.replace("WHERE p.p_brand",'WHERE '+predicate+' AND p.p_brand')
   branch=branch.replace('SUM(v.revenue)/7.0 AS avg_yearly','SUM(v.revenue) AS revenue').replace('SUM(x.price)/7.0 AS avg_yearly','SUM(x.price) AS revenue')
   branches.append('('+branch.strip().rstrip(';')+')')
  (ROOT/f'parallel_{kind}{count}.sql').write_text('SELECT SUM(revenue)/7.0 AS avg_yearly FROM (\n'+'\nUNION ALL\n'.join(branches)+'\n) batches;\n')
