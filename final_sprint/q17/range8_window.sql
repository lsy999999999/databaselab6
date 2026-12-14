SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey < 250000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 250000 AND p.p_partkey < 500000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 500000 AND p.p_partkey < 750000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 750000 AND p.p_partkey < 1000000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1000000 AND p.p_partkey < 1250000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1250000 AND p.p_partkey < 1500000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1500000 AND p.p_partkey < 1750000
) t WHERE l_quantity < 0.2*mean_q)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1750000
) t WHERE l_quantity < 0.2*mean_q)
) batches;
