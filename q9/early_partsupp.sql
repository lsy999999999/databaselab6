WITH selected_supply AS MATERIALIZED (
 SELECT ps.ps_partkey,ps.ps_suppkey,ps.ps_supplycost,s.s_nationkey
 FROM part p JOIN partsupp ps ON ps.ps_partkey=p.p_partkey
 JOIN supplier s ON s.s_suppkey=ps.ps_suppkey
 WHERE p.p_name LIKE '%green%'
), yearly AS (
 SELECT k.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate) AS o_year,
 SUM(l.l_extendedprice*(1-l.l_discount)-k.ps_supplycost*l.l_quantity) AS sum_profit
 FROM selected_supply k
 JOIN lineitem l ON l.l_partkey=k.ps_partkey AND l.l_suppkey=k.ps_suppkey
 JOIN orders o ON o.o_orderkey=l.l_orderkey
 GROUP BY k.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate)
)
SELECT n.n_name AS nation,y.o_year,SUM(y.sum_profit) AS sum_profit
FROM yearly y JOIN nation n ON n.n_nationkey=y.s_nationkey
GROUP BY n.n_name,y.o_year ORDER BY nation,o_year DESC;
