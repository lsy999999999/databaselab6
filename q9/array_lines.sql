SELECT n.n_name AS nation,y.o_year,SUM(y.sum_profit) AS sum_profit
FROM (
 SELECT s.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate) AS o_year,
 SUM(l.l_extendedprice*(1-l.l_discount)-ps.ps_supplycost*l.l_quantity) AS sum_profit
 FROM (
  SELECT l_partkey,l_suppkey,l_orderkey,l_extendedprice,l_discount,l_quantity
  FROM lineitem
  WHERE l_partkey=ANY(ARRAY(SELECT p_partkey FROM part WHERE p_name LIKE '%green%'))
  OFFSET 0
 ) l
 JOIN partsupp ps ON ps.ps_partkey=l.l_partkey AND ps.ps_suppkey=l.l_suppkey
 JOIN orders o ON o.o_orderkey=l.l_orderkey
 JOIN supplier s ON s.s_suppkey=l.l_suppkey
 GROUP BY s.s_nationkey,EXTRACT(YEAR FROM o.o_orderdate)
) y JOIN nation n ON n.n_nationkey=y.s_nationkey
GROUP BY n.n_name,y.o_year ORDER BY nation,o_year DESC;
