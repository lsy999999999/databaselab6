SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
SELECT SUM(t.part_rev) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(x.ep) FILTER (WHERE x.qty<a.thresh) AS part_rev
 FROM (SELECT 0.2*AVG(l.l_quantity) AS thresh,
 array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) a
 CROSS JOIN LATERAL unnest(a.items) AS x(qty numeric,ep numeric)
) t WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey < 500000
UNION ALL
SELECT SUM(t.part_rev) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(x.ep) FILTER (WHERE x.qty<a.thresh) AS part_rev
 FROM (SELECT 0.2*AVG(l.l_quantity) AS thresh,
 array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) a
 CROSS JOIN LATERAL unnest(a.items) AS x(qty numeric,ep numeric)
) t WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 500000 AND p.p_partkey < 1000000
UNION ALL
SELECT SUM(t.part_rev) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(x.ep) FILTER (WHERE x.qty<a.thresh) AS part_rev
 FROM (SELECT 0.2*AVG(l.l_quantity) AS thresh,
 array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) a
 CROSS JOIN LATERAL unnest(a.items) AS x(qty numeric,ep numeric)
) t WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1000000 AND p.p_partkey < 1500000
UNION ALL
SELECT SUM(t.part_rev) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(x.ep) FILTER (WHERE x.qty<a.thresh) AS part_rev
 FROM (SELECT 0.2*AVG(l.l_quantity) AS thresh,
 array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) a
 CROSS JOIN LATERAL unnest(a.items) AS x(qty numeric,ep numeric)
) t WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1500000
) t;
