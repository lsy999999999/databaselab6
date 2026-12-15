WITH items AS MATERIALIZED (
  SELECT l.l_partkey, l.l_quantity, l.l_extendedprice
  FROM part p
  JOIN lineitem l ON l.l_partkey = p.p_partkey
  WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX'
),
avgs AS MATERIALIZED (
  SELECT l_partkey, 0.2 * AVG(l_quantity) AS cutoff
  FROM items
  GROUP BY l_partkey
)
SELECT SUM(i.l_extendedprice) / 7.0 AS avg_yearly
FROM items i
JOIN avgs a ON a.l_partkey = i.l_partkey AND i.l_quantity < a.cutoff
WHERE i.l_quantity < (SELECT MAX(cutoff) FROM avgs);
