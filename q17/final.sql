SELECT SUM(l_extendedprice) / 7.0 AS avg_yearly
FROM (
    SELECT l.l_extendedprice,
           l.l_quantity,
           AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_quantity
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
) AS candidate_lines
WHERE l_quantity < 0.2 * mean_quantity;
