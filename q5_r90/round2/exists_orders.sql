SELECT n.n_name, SUM(li.l_extendedprice * (1 - li.l_discount)) AS revenue
FROM region r
JOIN nation n ON n.n_regionkey = r.r_regionkey
JOIN customer c ON c.c_nationkey = n.n_nationkey
JOIN orders o ON o.o_custkey = c.c_custkey
JOIN lineitem li ON li.l_orderkey = o.o_orderkey
  AND li.l_orderkey >= o.o_orderkey AND li.l_orderkey <= o.o_orderkey
JOIN supplier s ON s.s_suppkey = li.l_suppkey AND s.s_nationkey = c.c_nationkey
WHERE r.r_name = 'ASIA'
  AND o.o_orderdate >= DATE '1994-01-01'
  AND o.o_orderdate < DATE '1995-01-01'
  AND EXISTS (
    SELECT 1 FROM lineitem k
    JOIN supplier sk ON sk.s_suppkey = k.l_suppkey
    WHERE k.l_orderkey = o.o_orderkey
      AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
      AND sk.s_nationkey = c.c_nationkey
  )
GROUP BY n.n_name
ORDER BY revenue DESC;
