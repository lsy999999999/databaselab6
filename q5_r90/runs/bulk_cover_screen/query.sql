WITH eligible_orders AS MATERIALIZED (
    SELECT o.o_orderkey, c.c_nationkey
    FROM region AS r
    JOIN nation AS n ON n.n_regionkey = r.r_regionkey
    JOIN customer AS c ON c.c_nationkey = n.n_nationkey
    JOIN orders AS o ON o.o_custkey = c.c_custkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
),
candidate_lines AS (
    SELECT l.l_orderkey, l.l_suppkey, l.l_extendedprice, l.l_discount
    FROM lineitem AS l
    WHERE l.l_orderkey = ANY (ARRAY(SELECT o_orderkey FROM eligible_orders))
    OFFSET 0
)
SELECT n.n_name, SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM candidate_lines AS l
JOIN eligible_orders AS eo ON eo.o_orderkey = l.l_orderkey
JOIN nation AS n ON n.n_nationkey = eo.c_nationkey
WHERE ((l.l_suppkey, eo.c_nationkey) IN (
    SELECT s.s_suppkey, s.s_nationkey FROM supplier AS s
)) IS TRUE
GROUP BY n.n_name
ORDER BY revenue DESC;
