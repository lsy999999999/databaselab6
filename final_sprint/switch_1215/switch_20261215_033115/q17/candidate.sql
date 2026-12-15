SELECT SUM(v.revenue) / 7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
  WITH items AS MATERIALIZED (
    SELECT l_quantity, l_extendedprice
    FROM lineitem
    WHERE l_partkey = p.p_partkey
  )
  SELECT SUM(i.l_extendedprice) AS revenue
  FROM (SELECT 0.2 * AVG(l_quantity) AS cutoff FROM items) a
  JOIN items i ON i.l_quantity < a.cutoff
) v
WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX';
