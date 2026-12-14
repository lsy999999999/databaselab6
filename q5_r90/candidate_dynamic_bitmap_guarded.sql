WITH supplier_bounds AS MATERIALIZED (
    SELECT MIN(s_suppkey)::bigint AS lo, MAX(s_suppkey)::bigint AS hi
    FROM supplier
),
bitmap_seed AS MATERIALIZED (
    SELECT lo, hi,
           CASE WHEN hi - lo BETWEEN 0 AND 1000000
                THEN REPEAT('0', (hi - lo + 1)::integer)::varbit
           END AS zero_bits
    FROM supplier_bounds
    WHERE hi - lo BETWEEN 0 AND 1000000
),
country_bitmaps AS MATERIALIZED (
    SELECT n.n_nationkey, n.n_name, b.lo, b.hi,
           BIT_OR(SET_BIT(b.zero_bits, (s.s_suppkey::bigint - b.lo)::integer, 1)) AS supplier_bits
    FROM bitmap_seed AS b
    CROSS JOIN region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN supplier AS s ON s.s_nationkey = n.n_nationkey
    WHERE r.r_name = 'ASIA'
    GROUP BY n.n_nationkey, n.n_name, b.lo, b.hi
),
eligible_orders AS MATERIALIZED (
    SELECT o.o_orderkey, c.c_nationkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
)
SELECT cb.n_name,
       SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_orders AS eo
JOIN country_bitmaps AS cb ON cb.n_nationkey = eo.c_nationkey
JOIN LATERAL (
    SELECT li.l_extendedprice, li.l_discount
    FROM lineitem AS li
    WHERE li.l_orderkey = eo.o_orderkey
      AND CASE WHEN li.l_suppkey::bigint BETWEEN cb.lo AND cb.hi
               THEN GET_BIT(cb.supplier_bits, (li.l_suppkey::bigint - cb.lo)::integer) = 1
               ELSE false
          END
    OFFSET 0
) AS l ON true
WHERE (SELECT hi - lo BETWEEN 0 AND 1000000 FROM supplier_bounds) IS TRUE
GROUP BY cb.n_name
UNION ALL
SELECT n.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region AS r
JOIN nation AS n ON n.n_regionkey = r.r_regionkey
JOIN supplier AS s ON s.s_nationkey = n.n_nationkey
JOIN lineitem AS l ON l.l_suppkey = s.s_suppkey
JOIN orders AS o ON o.o_orderkey = l.l_orderkey
JOIN customer AS c ON c.c_custkey = o.o_custkey AND c.c_nationkey = s.s_nationkey
WHERE (SELECT hi - lo > 1000000 FROM supplier_bounds) IS TRUE
  AND r.r_name = 'ASIA'
  AND o.o_orderdate >= DATE '1994-01-01'
  AND o.o_orderdate < DATE '1995-01-01'
GROUP BY n.n_name
ORDER BY revenue DESC;
