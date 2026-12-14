-- Candidate only: not applied to the platform and not timed.
-- Keep the original joins, including customer/supplier nation equality.
WITH eligible_orders AS MATERIALIZED (
    SELECT o.o_orderkey, c.c_nationkey, n.n_name
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1994-01-01' + INTERVAL '1 year'
)
SELECT eo.n_name,
       SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_orders AS eo
JOIN lineitem AS l ON l.l_orderkey = eo.o_orderkey
JOIN supplier AS s ON s.s_suppkey = l.l_suppkey
                  AND s.s_nationkey = eo.c_nationkey
GROUP BY eo.n_name
ORDER BY revenue DESC;
