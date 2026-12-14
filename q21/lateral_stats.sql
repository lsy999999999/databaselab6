SELECT s.s_name,SUM(c.numwait)::bigint AS numwait
FROM (
 SELECT l1.l_suppkey,COUNT(*) AS numwait
 FROM lineitem l1
 JOIN orders o ON o.o_orderkey=l1.l_orderkey
 CROSS JOIN LATERAL (
  SELECT MIN(x.l_suppkey) AS all_min,MAX(x.l_suppkey) AS all_max,
   MIN(x.l_suppkey) FILTER(WHERE x.l_receiptdate>x.l_commitdate) AS late_min,
   MAX(x.l_suppkey) FILTER(WHERE x.l_receiptdate>x.l_commitdate) AS late_max
  FROM lineitem x WHERE x.l_orderkey=l1.l_orderkey
 ) a
 WHERE o.o_orderstatus='F' AND l1.l_receiptdate>l1.l_commitdate
 AND l1.l_suppkey=ANY(ARRAY(
  SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
  WHERE n.n_name='SAUDI ARABIA'
 ))
 AND a.all_min<>a.all_max AND a.late_min=a.late_max
 GROUP BY l1.l_suppkey
) c JOIN supplier s ON s.s_suppkey=c.l_suppkey
GROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;
