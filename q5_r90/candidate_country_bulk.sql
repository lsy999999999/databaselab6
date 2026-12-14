SELECT n.n_name, SUM(q.revenue) AS revenue
FROM region AS r
JOIN nation AS n ON n.n_regionkey = r.r_regionkey
JOIN LATERAL (
    SELECT SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
    FROM lineitem AS l
    WHERE l.l_orderkey = ANY (
        ARRAY(
            SELECT o.o_orderkey
            FROM customer AS c
            JOIN orders AS o ON o.o_custkey = c.c_custkey
            WHERE c.c_nationkey = n.n_nationkey
              AND o.o_orderdate >= DATE '1994-01-01'
              AND o.o_orderdate < DATE '1995-01-01'
        )
    )
      AND ((l.l_suppkey, n.n_nationkey) IN (
          SELECT s.s_suppkey, s.s_nationkey FROM supplier AS s
      )) IS TRUE
    HAVING COUNT(*) > 0
) AS q ON true
WHERE r.r_name = 'ASIA'
GROUP BY n.n_name
ORDER BY revenue DESC;
