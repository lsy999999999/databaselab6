SELECT n.n_name,SUM(totals.revenue) AS revenue
FROM (
 SELECT c.c_nationkey,SUM(k.l_extendedprice*(1-k.l_discount)) AS revenue
 FROM supplier s JOIN lineitem k ON k.l_suppkey=s.s_suppkey
 JOIN orders o ON o.o_orderkey=k.l_orderkey
 JOIN customer c ON c.c_custkey=o.o_custkey AND c.c_nationkey=s.s_nationkey
 WHERE s.s_nationkey=ANY(ARRAY(SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name='ASIA'))
 AND c.c_nationkey=ANY(ARRAY(SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey WHERE cr.r_name='ASIA'))
 AND o.o_orderdate>=DATE '1994-01-01' AND o.o_orderdate<DATE '1995-01-01'
 GROUP BY c.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
