SELECT n.n_name,SUM(t.revenue) AS revenue FROM (
( SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM region r
  JOIN nation n ON n.n_regionkey = r.r_regionkey
  JOIN customer c ON c.c_nationkey = n.n_nationkey
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN (
    SELECT DISTINCT sp.s_suppkey,sp.s_nationkey
    FROM supplier sp
    JOIN nation sn ON sn.n_nationkey=sp.s_nationkey
    JOIN region sr ON sr.r_regionkey=sn.n_regionkey
    WHERE sr.r_name='ASIA'

  ) s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE r.r_name = 'ASIA' AND mod(c.c_nationkey,2)=0
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
)
UNION ALL
( SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM region r
  JOIN nation n ON n.n_regionkey = r.r_regionkey
  JOIN customer c ON c.c_nationkey = n.n_nationkey
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN (
    SELECT DISTINCT sp.s_suppkey,sp.s_nationkey
    FROM supplier sp
    JOIN nation sn ON sn.n_nationkey=sp.s_nationkey
    JOIN region sr ON sr.r_regionkey=sn.n_regionkey
    WHERE sr.r_name='ASIA'

  ) s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE r.r_name = 'ASIA' AND mod(c.c_nationkey,2)<>0
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
)
) t JOIN nation n ON n.n_nationkey=t.c_nationkey GROUP BY n.n_name ORDER BY revenue DESC;
