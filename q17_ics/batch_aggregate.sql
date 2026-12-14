WITH selected AS MATERIALIZED (SELECT l.l_partkey,l.l_quantity,l.l_extendedprice FROM lineitem l
 WHERE l.l_partkey=ANY(ARRAY(SELECT p.p_partkey FROM part p WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'))),means AS (
 SELECT l_partkey,AVG(l_quantity) AS mean_quantity FROM selected GROUP BY l_partkey
)
SELECT SUM(s.l_extendedprice)/7.0 AS avg_yearly FROM selected s JOIN means m ON m.l_partkey=s.l_partkey
WHERE s.l_quantity<0.2*m.mean_quantity;
