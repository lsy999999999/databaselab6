SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
SELECT SUM(i.price) AS revenue
FROM (
 SELECT p.p_partkey, AVG(l.l_quantity)*0.2 AS threshold,
        array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey < 500000
 GROUP BY p.p_partkey
) b CROSS JOIN LATERAL unnest(b.items) AS i(qty numeric,price numeric)
WHERE i.qty<b.threshold
UNION ALL
SELECT SUM(i.price) AS revenue
FROM (
 SELECT p.p_partkey, AVG(l.l_quantity)*0.2 AS threshold,
        array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 500000 AND p.p_partkey < 1000000
 GROUP BY p.p_partkey
) b CROSS JOIN LATERAL unnest(b.items) AS i(qty numeric,price numeric)
WHERE i.qty<b.threshold
UNION ALL
SELECT SUM(i.price) AS revenue
FROM (
 SELECT p.p_partkey, AVG(l.l_quantity)*0.2 AS threshold,
        array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1000000 AND p.p_partkey < 1500000
 GROUP BY p.p_partkey
) b CROSS JOIN LATERAL unnest(b.items) AS i(qty numeric,price numeric)
WHERE i.qty<b.threshold
UNION ALL
SELECT SUM(i.price) AS revenue
FROM (
 SELECT p.p_partkey, AVG(l.l_quantity)*0.2 AS threshold,
        array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND p.p_partkey >= 1500000
 GROUP BY p.p_partkey
) b CROSS JOIN LATERAL unnest(b.items) AS i(qty numeric,price numeric)
WHERE i.qty<b.threshold
) t;
