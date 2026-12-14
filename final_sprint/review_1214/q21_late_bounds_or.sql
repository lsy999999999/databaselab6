SELECT s.s_name,SUM(c.numwait)::bigint AS numwait
FROM (
 SELECT l1.l_suppkey,COUNT(*) AS numwait
 FROM supplier sk
 JOIN nation n ON n.n_nationkey=sk.s_nationkey
 JOIN lineitem l1 ON l1.l_suppkey=sk.s_suppkey
 JOIN orders o ON o.o_orderkey=l1.l_orderkey
 WHERE n.n_name='SAUDI ARABIA' AND o.o_orderstatus='F'
 AND l1.l_receiptdate>l1.l_commitdate
 AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=o.o_orderkey AND l2.l_orderkey>=l1.l_orderkey AND l2.l_orderkey<=l1.l_orderkey AND (l2.l_suppkey<l1.l_suppkey OR l2.l_suppkey>l1.l_suppkey))
 AND NOT EXISTS(SELECT 1 FROM lineitem l3 WHERE l3.l_orderkey=l1.l_orderkey AND (l3.l_suppkey<l1.l_suppkey OR l3.l_suppkey>l1.l_suppkey) AND l3.l_receiptdate>l3.l_commitdate)
 GROUP BY l1.l_suppkey
) c JOIN supplier s ON s.s_suppkey=c.l_suppkey
GROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;
