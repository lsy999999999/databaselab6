SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
(SELECT SUM(v.revenue) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE mod(mod(p.p_partkey,4)+4,4) = 0 AND p.p_brand='Brand#23' AND p.p_container='MED BOX')
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE mod(mod(p.p_partkey,4)+4,4) = 1 AND p.p_brand='Brand#23' AND p.p_container='MED BOX')
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE mod(mod(p.p_partkey,4)+4,4) = 2 AND p.p_brand='Brand#23' AND p.p_container='MED BOX')
UNION ALL
(SELECT SUM(v.revenue) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE mod(mod(p.p_partkey,4)+4,4) = 3 AND p.p_brand='Brand#23' AND p.p_container='MED BOX')
) batches;
