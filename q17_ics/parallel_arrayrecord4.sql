SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
(SELECT SUM(x.price) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.items) AS x(quantity numeric,price numeric)
WHERE mod(mod(p.p_partkey,4)+4,4) = 0 AND p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity)
UNION ALL
(SELECT SUM(x.price) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.items) AS x(quantity numeric,price numeric)
WHERE mod(mod(p.p_partkey,4)+4,4) = 1 AND p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity)
UNION ALL
(SELECT SUM(x.price) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.items) AS x(quantity numeric,price numeric)
WHERE mod(mod(p.p_partkey,4)+4,4) = 2 AND p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity)
UNION ALL
(SELECT SUM(x.price) AS revenue
FROM part p
CROSS JOIN LATERAL (
 SELECT AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey
) b
CROSS JOIN LATERAL unnest(b.items) AS x(quantity numeric,price numeric)
WHERE mod(mod(p.p_partkey,4)+4,4) = 3 AND p.p_brand='Brand#23' AND p.p_container='MED BOX' AND x.quantity<0.2*b.mean_quantity)
) batches;
