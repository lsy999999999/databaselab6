WITH country_suppliers AS MATERIALIZED (
    SELECT n.n_nationkey, n.n_name,
           ARRAY_AGG(s.s_suppkey ORDER BY s.s_suppkey) AS supplier_keys
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN supplier AS s ON s.s_nationkey = n.n_nationkey
    WHERE r.r_name = 'ASIA'
    GROUP BY n.n_nationkey, n.n_name
),
eligible_pairs AS MATERIALIZED (
    SELECT DISTINCT cs.n_name, li.l_orderkey, li.l_suppkey
    FROM country_suppliers AS cs
    JOIN customer AS c ON c.c_nationkey = cs.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    JOIN LATERAL (
        SELECT l.l_orderkey, l.l_suppkey
        FROM lineitem AS l
        WHERE l.l_orderkey = o.o_orderkey
          AND l.l_suppkey = ANY(cs.supplier_keys)
        OFFSET 0
    ) AS li ON true
    WHERE o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
)
SELECT p.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM eligible_pairs AS p
JOIN lineitem AS l ON l.l_orderkey = p.l_orderkey
                 AND l.l_suppkey = p.l_suppkey
GROUP BY p.n_name
ORDER BY revenue DESC;
