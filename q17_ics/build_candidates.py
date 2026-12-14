import pathlib
ROOT=pathlib.Path(__file__).resolve().parent
(ROOT/'window.sql').write_text((ROOT.parent/'q17/final.sql').read_text())
(ROOT/'aggregate.sql').write_text((ROOT.parent/'q17/candidate_aggregate.sql').read_text())
lateral="""SELECT SUM(w.l_extendedprice)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) w
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
AND w.l_quantity < 0.2*w.mean_quantity;
"""
(ROOT/'lateral_window.sql').write_text(lateral)
(ROOT/'lateral_sum.sql').write_text("""SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX';
""")
(ROOT/'lateral_twopass.sql').write_text("""SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(l.l_extendedprice) AS revenue
 FROM lineitem l
 WHERE l.l_partkey=p.p_partkey
 AND l.l_quantity < (SELECT 0.2*AVG(k.l_quantity) FROM lineitem k WHERE k.l_partkey=p.p_partkey)
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX';
""")
(ROOT/'aggregate_filtered.sql').write_text("""WITH means AS MATERIALIZED (
 SELECT l.l_partkey,0.2*AVG(l.l_quantity) AS cutoff
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY l.l_partkey
)
SELECT SUM(l.l_extendedprice)/7.0 AS avg_yearly
FROM means m JOIN lineitem l ON l.l_partkey=m.l_partkey
WHERE l.l_quantity<m.cutoff;
""")
(ROOT/'array_batch.sql').write_text("""SELECT SUM(x.price)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(l.l_quantity ORDER BY l.l_orderkey,l.l_linenumber) AS qs,array_agg(l.l_extendedprice ORDER BY l.l_orderkey,l.l_linenumber) AS ps
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.qs,b.ps) AS x(quantity,price)
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity;
""")
# Independent complete per-part groups let Parallel Append schedule work without splitting a window partition.
for kind,src in [('window',(ROOT/'window.sql').read_text()),('lateral',(ROOT/'lateral_sum.sql').read_text())]:
 for count in [2,4]:
  branches=[]
  for k in range(count):
   predicate=f'mod(p.p_partkey,{count}) = {k}' if k>0 or count==2 else f'mod(p.p_partkey,{count}) <= 0'
   # Cover negative keys as well, although TPCH keys observed positive. Use normalized remainder.
   predicate=f'mod(mod(p.p_partkey,{count})+{count},{count}) = {k}'
   if kind=='window':
    branch=src.replace("WHERE p.p_brand",'WHERE '+predicate+' AND p.p_brand').replace('SUM(l_extendedprice) / 7.0 AS avg_yearly','SUM(l_extendedprice) AS revenue')
   else:branch=src.replace("WHERE p.p_brand",'WHERE '+predicate+' AND p.p_brand').replace('SUM(v.revenue)/7.0 AS avg_yearly','SUM(v.revenue) AS revenue')
   branches.append('('+branch.strip().rstrip(';')+')')
  (ROOT/f'parallel_{kind}{count}.sql').write_text('SELECT SUM(revenue)/7.0 AS avg_yearly FROM (\n'+'\nUNION ALL\n'.join(branches)+'\n) batches;\n')
