SELECT n.n_name,SUM(t.revenue) AS revenue
FROM (
 SELECT p.c_nationkey,SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue
 FROM (
 SELECT DISTINCT c.c_nationkey,k.l_orderkey,k.l_suppkey
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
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

 ORDER BY k.l_orderkey,k.l_suppkey,c.c_nationkey
 ) p
 JOIN lineitem li ON li.l_orderkey=p.l_orderkey AND li.l_suppkey=p.l_suppkey
 GROUP BY p.c_nationkey
) t
JOIN nation n ON n.n_nationkey=t.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
