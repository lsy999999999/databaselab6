SELECT a.n_name,SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue
FROM (
 SELECT o.o_orderkey,c.c_nationkey,n.n_name
 FROM orders o JOIN customer c ON c.c_custkey=o.o_custkey
 JOIN nation n ON n.n_nationkey=c.c_nationkey
 JOIN region r ON r.r_regionkey=n.n_regionkey
 WHERE r.r_name='ASIA' AND o.o_orderdate>=DATE '1994-01-01' AND o.o_orderdate<DATE '1995-01-01'
 ORDER BY o.o_orderkey OFFSET 0
) a
JOIN lineitem li ON li.l_orderkey=a.o_orderkey AND li.l_orderkey>=a.o_orderkey AND li.l_orderkey<=a.o_orderkey
JOIN supplier s ON s.s_suppkey=li.l_suppkey AND s.s_nationkey=a.c_nationkey
GROUP BY a.n_name ORDER BY revenue DESC;
