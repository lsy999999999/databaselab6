SELECT SUM(x.price)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(l.l_quantity ORDER BY l.l_orderkey,l.l_linenumber) AS qs,array_agg(l.l_extendedprice ORDER BY l.l_orderkey,l.l_linenumber) AS ps
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.qs,b.ps) AS x(quantity,price)
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity;
