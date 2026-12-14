WITH groups AS NOT MATERIALIZED (
 SELECT p.p_partkey,AVG(l.l_quantity) AS mean_quantity,array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX'
 GROUP BY p.p_partkey
)
SELECT SUM(x.price)/7.0 AS avg_yearly
FROM groups g CROSS JOIN LATERAL unnest(g.items) AS x(quantity numeric,price numeric)
WHERE x.quantity<0.2*g.mean_quantity;
