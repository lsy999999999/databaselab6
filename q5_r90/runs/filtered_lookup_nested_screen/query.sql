SELECT n.n_name,
       SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region AS r
JOIN nation AS n ON n.n_regionkey = r.r_regionkey
JOIN customer AS c ON c.c_nationkey = n.n_nationkey
JOIN orders AS o ON o.o_custkey = c.c_custkey
JOIN LATERAL (
    SELECT li.l_extendedprice, li.l_discount
    FROM lineitem AS li
    WHERE li.l_orderkey = o.o_orderkey
      AND ((li.l_suppkey, c.c_nationkey) IN (
          SELECT s.s_suppkey, s.s_nationkey FROM supplier AS s
      )) IS TRUE
    OFFSET 0
) AS l ON true
WHERE r.r_name = 'ASIA'
  AND o.o_orderdate >= DATE '1994-01-01'
  AND o.o_orderdate < DATE '1995-01-01'
GROUP BY n.n_name
ORDER BY revenue DESC;
