WITH asia_suppliers AS NOT MATERIALIZED (
 SELECT s.s_suppkey,s.s_nationkey
 FROM supplier s JOIN nation ns ON ns.n_nationkey=s.s_nationkey
 JOIN region rs ON rs.r_regionkey=ns.n_regionkey WHERE rs.r_name='ASIA'
)
SELECT hits.n_name, SUM(hits.line_revenue) AS revenue
FROM (
    SELECT n.n_name, li.l_orderkey, li.l_linenumber,
           MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
    FROM region r
    JOIN nation n ON n.n_regionkey = r.r_regionkey
    JOIN customer c ON c.c_nationkey = n.n_nationkey
    JOIN orders o ON o.o_custkey = c.c_custkey
    JOIN lineitem k ON k.l_orderkey = o.o_orderkey
      AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
    JOIN asia_suppliers s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
    JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
    WHERE r.r_name = 'ASIA'
      AND o.o_orderdate >= DATE '1994-01-01'
      AND o.o_orderdate < DATE '1995-01-01'
    GROUP BY n.n_name, li.l_orderkey, li.l_linenumber
) hits
GROUP BY hits.n_name
ORDER BY revenue DESC;
