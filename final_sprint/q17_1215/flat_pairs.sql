SELECT SUM(x.price) / 7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
  SELECT AVG(l.l_quantity) * 0.2 AS cutoff,
         array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS pairs
  FROM lineitem l WHERE l.l_partkey = p.p_partkey
) g
CROSS JOIN LATERAL unnest(g.pairs) AS x(qty numeric, price numeric)
WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX'
  AND x.qty < g.cutoff;
