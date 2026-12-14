SELECT n.n_name AS nation,y.o_year::numeric AS o_year,SUM(y.sum_profit) AS sum_profit
FROM (
 SELECT s.s_nationkey,date_part('year',o.o_orderdate)::int4 AS o_year,
 SUM(l.l_extendedprice*(1-l.l_discount)-ps.ps_supplycost*l.l_quantity) AS sum_profit
 FROM part p
 JOIN partsupp ps ON ps.ps_partkey=p.p_partkey
 JOIN lineitem l ON l.l_partkey=ps.ps_partkey AND l.l_suppkey=ps.ps_suppkey
 JOIN orders o ON o.o_orderkey=l.l_orderkey
 JOIN supplier s ON s.s_suppkey=l.l_suppkey
 WHERE p.p_name LIKE '%green%'
 GROUP BY s.s_nationkey,date_part('year',o.o_orderdate)::int4
) y JOIN nation n ON n.n_nationkey=y.s_nationkey
GROUP BY n.n_name,y.o_year ORDER BY nation,o_year DESC;
