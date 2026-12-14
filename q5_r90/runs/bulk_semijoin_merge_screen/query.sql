WITH eligible_orders AS MATERIALIZED (
    SELECT o.o_orderkey, c.c_nationkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
),
key_lines AS (
    SELECT l.l_orderkey, l.l_suppkey
    FROM lineitem AS l
    WHERE l.l_orderkey = ANY (ARRAY(SELECT o_orderkey FROM eligible_orders))
    OFFSET 0
),
eligible_pairs AS MATERIALIZED (
    SELECT DISTINCT eo.c_nationkey, kl.l_orderkey, kl.l_suppkey
    FROM key_lines AS kl
    JOIN eligible_orders AS eo ON eo.o_orderkey = kl.l_orderkey
    WHERE ((kl.l_suppkey, eo.c_nationkey) IN (
        SELECT s.s_suppkey, s.s_nationkey FROM supplier AS s
    )) IS TRUE
)
SELECT n.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_pairs AS p
JOIN lineitem AS l ON l.l_orderkey = p.l_orderkey
                 AND l.l_suppkey = p.l_suppkey
JOIN nation AS n ON n.n_nationkey = p.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC;
