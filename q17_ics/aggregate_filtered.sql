WITH means AS MATERIALIZED (
 SELECT l.l_partkey,0.2*AVG(l.l_quantity) AS cutoff
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY l.l_partkey
)
SELECT SUM(l.l_extendedprice)/7.0 AS avg_yearly
FROM means m JOIN lineitem l ON l.l_partkey=m.l_partkey
WHERE l.l_quantity<m.cutoff;
