SELECT SUM(i.l_extendedprice) / 7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
  WITH lines AS MATERIALIZED (
    SELECT l_quantity, l_extendedprice FROM lineitem
    WHERE l_partkey = p.p_partkey
  )
  SELECT l_extendedprice FROM lines
  WHERE l_quantity < (SELECT 0.2 * AVG(l_quantity) FROM lines)
) i
WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX';
