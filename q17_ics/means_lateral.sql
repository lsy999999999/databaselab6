WITH means AS MATERIALIZED (
 SELECT p.p_partkey,0.2*AVG(l.l_quantity) AS cutoff
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY p.p_partkey
)
SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM means m CROSS JOIN LATERAL (
 SELECT SUM(l.l_extendedprice) AS revenue FROM lineitem l WHERE l.l_partkey=m.p_partkey AND l.l_quantity<m.cutoff
) v;
