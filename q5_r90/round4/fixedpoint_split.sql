SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, COALESCE(SUM(hits.line_integer),0) / 10000.0000 + COALESCE(SUM(hits.line_fallback),0) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(CASE WHEN li.l_discount BETWEEN 0 AND 1 AND li.l_extendedprice <> 'NaN'::numeric THEN (li.l_extendedprice * 100)::bigint * (100 - (li.l_discount * 100)::bigint) END) AS line_integer,
         MAX(CASE WHEN li.l_discount BETWEEN 0 AND 1 AND li.l_extendedprice <> 'NaN'::numeric THEN NULL::numeric ELSE li.l_extendedprice * (1 - li.l_discount) END) AS line_fallback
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
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC;
