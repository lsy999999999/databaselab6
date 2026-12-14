SELECT n.n_name,SUM(t.revenue) AS revenue
FROM (
 SELECT co.c_nationkey,SUM(k.l_extendedprice*(1-k.l_discount)) AS revenue
 FROM supplier s JOIN lineitem k ON k.l_suppkey=s.s_suppkey
 JOIN (
  SELECT o.o_orderkey,c.c_nationkey
  FROM customer c JOIN orders o ON o.o_custkey=c.c_custkey
  WHERE c.c_nationkey=ANY(ARRAY(SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey WHERE cr.r_name='ASIA'))
  AND o.o_orderdate>=DATE '1994-01-01' AND o.o_orderdate<DATE '1995-01-01'
  OFFSET 0
 ) co ON co.o_orderkey=k.l_orderkey AND co.c_nationkey=s.s_nationkey
 WHERE s.s_nationkey=ANY(ARRAY(SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name='ASIA'))
 GROUP BY co.c_nationkey
) t JOIN nation n ON n.n_nationkey=t.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
