-- Local checks only. Do not submit this file.
WITH region(r_regionkey,r_name) AS (VALUES(0,'ASIA'),(1,'EUROPE')),
nation(n_nationkey,n_name,n_regionkey) AS (VALUES(1,'SAME',0),(2,'SAME',0),(3,'EUROPE',1)),
customer(c_custkey,c_nationkey) AS (VALUES(1,1),(2,2),(3,3)),
supplier(s_suppkey,s_nationkey) AS (VALUES(10,1),(11,1),(20,2),(30,3)),
orders(o_orderkey,o_custkey,o_orderdate) AS (VALUES(29999999,1,DATE '1994-01-01'),(200,2,DATE '1994-12-31'),(300,3,DATE '1994-05-01'),(400,1,DATE '1993-12-31'),(500,1,DATE '1995-01-01'),(30000000,1,DATE '1994-03-01')),
lineitem(l_orderkey,l_linenumber,l_suppkey,l_extendedprice,l_discount) AS (VALUES
 (29999999,1,10,100::numeric(15,2),0.10::numeric(15,2)),(29999999,2,10,200,0.20),(29999999,3,20,999,0),
 (200,1,20,-10,1),(200,2,11,999,0),(300,1,30,999,0),(400,1,10,999,0),(500,1,10,999,0),(30000000,1,11,30,1.25)),
gold AS (
SELECT n_name, SUM(l_extendedprice * (1 - l_discount)) AS revenue
FROM customer, orders, lineitem, supplier, nation, region
WHERE c_custkey = o_custkey
  AND l_orderkey = o_orderkey
  AND l_suppkey = s_suppkey
  AND c_nationkey = s_nationkey
  AND s_nationkey = n_nationkey
  AND n_regionkey = r_regionkey
  AND r_name = 'ASIA'
  AND o_orderdate >= DATE '1994-01-01'
  AND o_orderdate < DATE '1994-01-01' + INTERVAL '1 year'
GROUP BY n_name
ORDER BY revenue DESC
),
a AS (
SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey
    AND (s.s_nationkey = c.c_nationkey) IS TRUE
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC
),
b AS (
SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN (
    SELECT o_orderkey, o_custkey FROM orders
    WHERE o_orderdate >= DATE '1994-01-01'
      AND o_orderdate < DATE '1995-01-01'
      AND o_orderkey < 30000000
    UNION ALL
    SELECT o_orderkey, o_custkey FROM orders
    WHERE o_orderdate >= DATE '1994-01-01'
      AND o_orderdate < DATE '1995-01-01'
      AND o_orderkey >= 30000000
  ) o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC
)
SELECT NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM a) UNION ALL (SELECT * FROM a EXCEPT ALL SELECT * FROM gold)) AS a_matches,
       NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM b) UNION ALL (SELECT * FROM b EXCEPT ALL SELECT * FROM gold)) AS b_matches,
       (SELECT COUNT(*) FROM gold) AS expected_groups,
       (SELECT SUM(revenue) FROM gold) AS expected_revenue;
