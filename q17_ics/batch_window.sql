SELECT SUM(w.l_extendedprice)/7.0 AS avg_yearly FROM (SELECT s.*,AVG(s.l_quantity) OVER(PARTITION BY s.l_partkey) AS mean_quantity FROM (SELECT l.l_partkey,l.l_quantity,l.l_extendedprice FROM lineitem l
 WHERE l.l_partkey=ANY(ARRAY(SELECT p.p_partkey FROM part p WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'))) s) w WHERE w.l_quantity<0.2*w.mean_quantity;
