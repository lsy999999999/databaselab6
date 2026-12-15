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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey < 166666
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 166666 AND p.p_partkey < 333332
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 333332 AND p.p_partkey < 499998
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 499998 AND p.p_partkey < 666664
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 666664 AND p.p_partkey < 833330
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 833330 AND p.p_partkey < 999996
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 999996 AND p.p_partkey < 1166662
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1166662 AND p.p_partkey < 1333328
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1333328 AND p.p_partkey < 1499994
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1499994 AND p.p_partkey < 1666660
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1666660 AND p.p_partkey < 1833326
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
      WHERE p.p_brand = 'Brand#23' AND p.p_container = 'MED BOX' AND p.p_partkey >= 1833326
      GROUP BY p.p_partkey
    ) g
    CROSS JOIN LATERAL unnest(g.qtys, g.prices) AS u(qty, price)
    WHERE u.qty < g.cutoff
  )
) t;
