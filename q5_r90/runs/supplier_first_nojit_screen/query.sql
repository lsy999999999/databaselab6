WITH eligible_pairs AS MATERIALIZED (
    SELECT DISTINCT n.n_name, l.l_orderkey, l.l_suppkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    JOIN supplier AS s ON s.s_nationkey = c.c_nationkey
    JOIN lineitem AS l ON l.l_suppkey = s.s_suppkey
                     AND l.l_orderkey = o.o_orderkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
      AND (s.s_nationkey IN (
          SELECT ns.n_nationkey
          FROM nation AS ns
          JOIN region AS rs ON rs.r_regionkey = ns.n_regionkey
          WHERE rs.r_name = 'ASIA'
      )) IS TRUE
)
SELECT p.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_pairs AS p
JOIN LATERAL (
    SELECT li.l_extendedprice, li.l_discount
    FROM lineitem AS li
    WHERE li.l_suppkey = p.l_suppkey
      AND li.l_orderkey = p.l_orderkey
    OFFSET 0
) AS l ON true
GROUP BY p.n_name
ORDER BY revenue DESC;
