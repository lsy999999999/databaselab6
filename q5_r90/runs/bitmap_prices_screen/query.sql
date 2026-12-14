WITH eligible_pairs AS MATERIALIZED (
    SELECT DISTINCT n.n_name, l.l_orderkey, l.l_suppkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    JOIN lineitem AS l ON l.l_orderkey = o.o_orderkey
    JOIN supplier AS s ON s.s_suppkey = l.l_suppkey
                      AND s.s_nationkey = c.c_nationkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
),
order_sets AS MATERIALIZED (
    SELECT ARRAY_AGG(DISTINCT l_orderkey) FILTER (WHERE l_orderkey % 2 = 0) AS even_keys,
           ARRAY_AGG(DISTINCT l_orderkey) FILTER (WHERE l_orderkey % 2 <> 0) AS odd_keys
    FROM eligible_pairs
),
price_lines AS (
    SELECT l.l_orderkey, l.l_suppkey, l.l_extendedprice, l.l_discount
    FROM order_sets AS k
    JOIN LATERAL (
        SELECT li.l_orderkey, li.l_suppkey, li.l_extendedprice, li.l_discount
        FROM lineitem AS li
        WHERE li.l_orderkey = ANY(k.even_keys)
           OR li.l_orderkey = ANY(k.odd_keys)
        OFFSET 0
    ) AS l ON true
)
SELECT p.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_pairs AS p
JOIN price_lines AS l ON l.l_orderkey = p.l_orderkey
                    AND l.l_suppkey = p.l_suppkey
GROUP BY p.n_name
ORDER BY revenue DESC;
