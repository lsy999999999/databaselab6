
SELECT n_name, SUM(revenue) AS revenue
FROM (
(SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
    AND o.o_orderkey < 15000000
    AND k.l_orderkey < 15000000
    AND li.l_orderkey < 15000000
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name)
UNION ALL
(SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
    AND o.o_orderkey >= 15000000
    AND o.o_orderkey < 30000000
    AND k.l_orderkey >= 15000000
    AND k.l_orderkey < 30000000
    AND li.l_orderkey >= 15000000
    AND li.l_orderkey < 30000000
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name)
UNION ALL
(SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
    AND o.o_orderkey >= 30000000
    AND o.o_orderkey < 45000000
    AND k.l_orderkey >= 30000000
    AND k.l_orderkey < 45000000
    AND li.l_orderkey >= 30000000
    AND li.l_orderkey < 45000000
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name)
UNION ALL
(SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
    AND o.o_orderkey >= 45000000
    AND k.l_orderkey >= 45000000
    AND li.l_orderkey >= 45000000
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name)
) AS parts
GROUP BY n_name
ORDER BY revenue DESC;
