SELECT eo.n_name, SUM(li.l_extendedprice * (1-li.l_discount)) AS revenue
FROM (
 SELECT o.o_orderkey,c.c_nationkey,n.n_name
 FROM region r JOIN nation n ON n.n_regionkey=r.r_regionkey
 JOIN customer c ON c.c_nationkey=n.n_nationkey
 JOIN orders o ON o.o_custkey=c.c_custkey
 WHERE r.r_name='ASIA'
 AND o.o_orderdate >= DATE '1994-01-01' AND o.o_orderdate < DATE '1995-01-01'
 OFFSET 0
) eo
JOIN lineitem li ON li.l_orderkey=eo.o_orderkey
 AND li.l_orderkey >= eo.o_orderkey AND li.l_orderkey <= eo.o_orderkey
JOIN supplier s ON s.s_suppkey=li.l_suppkey AND s.s_nationkey=eo.c_nationkey
WHERE (EXISTS (
 SELECT 1 FROM lineitem k
 WHERE k.l_orderkey=eo.o_orderkey
 AND ((k.l_suppkey,eo.c_nationkey) IN (SELECT sk.s_suppkey,sk.s_nationkey FROM supplier sk)) IS TRUE
)) IS TRUE
GROUP BY eo.n_name ORDER BY revenue DESC;
