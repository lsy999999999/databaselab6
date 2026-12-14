SELECT SUM(revenue)/7.0 AS avg_yearly FROM (
(SELECT SUM(l_extendedprice) AS revenue
FROM (
    SELECT l.l_extendedprice,
           l.l_quantity,
           AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_quantity
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE mod(mod(p.p_partkey,4)+4,4) = 0 AND p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
) AS candidate_lines
WHERE l_quantity < 0.2 * mean_quantity)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
    SELECT l.l_extendedprice,
           l.l_quantity,
           AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_quantity
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE mod(mod(p.p_partkey,4)+4,4) = 1 AND p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
) AS candidate_lines
WHERE l_quantity < 0.2 * mean_quantity)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
    SELECT l.l_extendedprice,
           l.l_quantity,
           AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_quantity
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE mod(mod(p.p_partkey,4)+4,4) = 2 AND p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
) AS candidate_lines
WHERE l_quantity < 0.2 * mean_quantity)
UNION ALL
(SELECT SUM(l_extendedprice) AS revenue
FROM (
    SELECT l.l_extendedprice,
           l.l_quantity,
           AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_quantity
    FROM part AS p
    JOIN lineitem AS l ON l.l_partkey = p.p_partkey
    WHERE mod(mod(p.p_partkey,4)+4,4) = 3 AND p.p_brand = 'Brand#23'
      AND p.p_container = 'MED BOX'
) AS candidate_lines
WHERE l_quantity < 0.2 * mean_quantity)
) batches;
