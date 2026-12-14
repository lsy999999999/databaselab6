WITH eligible_pairs AS MATERIALIZED (
    SELECT DISTINCT c.c_nationkey, l.l_orderkey, l.l_suppkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    JOIN lineitem AS l ON l.l_orderkey = o.o_orderkey
    JOIN supplier AS s ON s.s_suppkey = l.l_suppkey
                      AND s.s_nationkey = c.c_nationkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
)
SELECT n.n_name,
       SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_pairs AS p
JOIN lineitem AS l ON l.l_orderkey = p.l_orderkey
                 AND l.l_suppkey = p.l_suppkey
JOIN nation AS n ON n.n_nationkey = p.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC;
