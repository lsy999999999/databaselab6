WITH candidate_lines AS MATERIALIZED (
    SELECT l.l_partkey, l.l_quantity, l.l_extendedprice
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
),
quantity_means AS (
    SELECT l_partkey, AVG(l_quantity) AS mean_quantity
    FROM candidate_lines
    GROUP BY l_partkey
)
SELECT SUM(l.l_extendedprice) / 7.0 AS avg_yearly
FROM candidate_lines AS l
JOIN quantity_means AS m ON m.l_partkey = l.l_partkey
WHERE l.l_quantity < 0.2 * m.mean_quantity;
