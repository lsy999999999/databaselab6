SELECT n.n_name AS nation,y.o_year,SUM(y.sum_profit) AS sum_profit
FROM (
 SELECT k.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate) AS o_year,
 SUM(l.l_extendedprice*(1-l.l_discount)-k.ps_supplycost*l.l_quantity) AS sum_profit
 FROM part p
 JOIN LATERAL (
  SELECT l_orderkey,l_suppkey,l_extendedprice,l_discount,l_quantity
  FROM lineitem li WHERE li.l_partkey=p.p_partkey OFFSET 0
 ) l ON true
 JOIN (
  SELECT ps.ps_partkey,ps.ps_suppkey,ps.ps_supplycost,s.s_nationkey
  FROM part pp JOIN partsupp ps ON ps.ps_partkey=pp.p_partkey
  JOIN supplier s ON s.s_suppkey=ps.ps_suppkey
  WHERE pp.p_name LIKE '%green%' OFFSET 0
 ) k ON k.ps_partkey=p.p_partkey AND k.ps_suppkey=l.l_suppkey
 JOIN orders o ON o.o_orderkey=l.l_orderkey
 WHERE p.p_name LIKE '%green%'
 GROUP BY k.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate)
) y JOIN nation n ON n.n_nationkey=y.s_nationkey
GROUP BY n.n_name,y.o_year ORDER BY nation,o_year DESC;
