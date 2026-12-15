SELECT SUM(rev) / 7.0 AS avg_yearly
FROM (
  (
    SELECT SUM(u.price) AS rev
    FROM (
      SELECT p.p_partkey,
             0.2 * AVG(l.l_quantity) AS cutoff,
             array_agg(l.l_quantity) AS qtys,
             array_agg(l.l_extendedprice) AS prices
      FROM part p
      JOIN lineitem l ON l.l_partkey = p.p_partkey
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey < 500000
      GROUP BY p.p_partkey
    ) g
    CROSS JOIN LATERAL unnest(g.qtys, g.prices) AS u(qty, price)
    WHERE u.qty < g.cutoff
  )
  UNION ALL
  (
    SELECT SUM(u.price) AS rev
    FROM (
      SELECT p.p_partkey,
             0.2 * AVG(l.l_quantity) AS cutoff,
             array_agg(l.l_quantity) AS qtys,
             array_agg(l.l_extendedprice) AS prices
      FROM part p
      JOIN lineitem l ON l.l_partkey = p.p_partkey
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 500000 AND p.p_partkey < 1000000
      GROUP BY p.p_partkey
    ) g
    CROSS JOIN LATERAL unnest(g.qtys, g.prices) AS u(qty, price)
    WHERE u.qty < g.cutoff
  )
  UNION ALL
  (
    SELECT SUM(u.price) AS rev
    FROM (
      SELECT p.p_partkey,
             0.2 * AVG(l.l_quantity) AS cutoff,
             array_agg(l.l_quantity) AS qtys,
             array_agg(l.l_extendedprice) AS prices
      FROM part p
      JOIN lineitem l ON l.l_partkey = p.p_partkey
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1000000 AND p.p_partkey < 1500000
      GROUP BY p.p_partkey
    ) g
    CROSS JOIN LATERAL unnest(g.qtys, g.prices) AS u(qty, price)
    WHERE u.qty < g.cutoff
  )
  UNION ALL
  (
    SELECT SUM(u.price) AS rev
    FROM (
      SELECT p.p_partkey,
             0.2 * AVG(l.l_quantity) AS cutoff,
             array_agg(l.l_quantity) AS qtys,
             array_agg(l.l_extendedprice) AS prices
      FROM part p
      JOIN lineitem l ON l.l_partkey = p.p_partkey
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1500000
      GROUP BY p.p_partkey
    ) g
    CROSS JOIN LATERAL unnest(g.qtys, g.prices) AS u(qty, price)
    WHERE u.qty < g.cutoff
  )
) t;
