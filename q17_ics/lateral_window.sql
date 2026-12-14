SELECT SUM(w.l_extendedprice)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) w
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
AND w.l_quantity < 0.2*w.mean_quantity;
