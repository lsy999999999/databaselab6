SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey < 250000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 250000 AND p.p_partkey < 500000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 500000 AND p.p_partkey < 750000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 750000 AND p.p_partkey < 1000000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1000000 AND p.p_partkey < 1250000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1250000 AND p.p_partkey < 1500000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1500000 AND p.p_partkey < 1750000)
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1750000)
) batches;
