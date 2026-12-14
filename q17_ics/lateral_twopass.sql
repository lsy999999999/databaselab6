SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(l.l_extendedprice) AS revenue
 FROM lineitem l
 WHERE l.l_partkey=p.p_partkey
 AND l.l_quantity < (SELECT 0.2*AVG(k.l_quantity) FROM lineitem k WHERE k.l_partkey=p.p_partkey)
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX';
