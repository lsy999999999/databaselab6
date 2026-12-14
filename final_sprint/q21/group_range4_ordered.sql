SELECT s.s_name,SUM(c.numwait)::bigint AS numwait
FROM (
(SELECT g.l_suppkey,SUM(g.numwait) AS numwait
FROM (
 SELECT l.l_orderkey,MIN(l.l_suppkey) AS l_suppkey,COUNT(*) AS numwait
 FROM lineitem l
 WHERE l.l_receiptdate>l.l_commitdate AND l.l_suppkey IS NOT NULL AND l.l_orderkey < 15000000
 GROUP BY l.l_orderkey
 HAVING MIN(l.l_suppkey)=MAX(l.l_suppkey)
 AND MIN(l.l_suppkey)=ANY(ARRAY(
 SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
 WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey))
 ORDER BY l.l_orderkey
) g JOIN orders o ON o.o_orderkey=g.l_orderkey
WHERE o.o_orderstatus='F'
AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=g.l_orderkey AND l2.l_suppkey<>g.l_suppkey)
GROUP BY g.l_suppkey)
UNION ALL
(SELECT g.l_suppkey,SUM(g.numwait) AS numwait
FROM (
 SELECT l.l_orderkey,MIN(l.l_suppkey) AS l_suppkey,COUNT(*) AS numwait
 FROM lineitem l
 WHERE l.l_receiptdate>l.l_commitdate AND l.l_suppkey IS NOT NULL AND l.l_orderkey >= 15000000 AND l.l_orderkey < 30000000
 GROUP BY l.l_orderkey
 HAVING MIN(l.l_suppkey)=MAX(l.l_suppkey)
 AND MIN(l.l_suppkey)=ANY(ARRAY(
 SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
 WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey))
 ORDER BY l.l_orderkey
) g JOIN orders o ON o.o_orderkey=g.l_orderkey
WHERE o.o_orderstatus='F'
AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=g.l_orderkey AND l2.l_suppkey<>g.l_suppkey)
GROUP BY g.l_suppkey)
UNION ALL
(SELECT g.l_suppkey,SUM(g.numwait) AS numwait
FROM (
 SELECT l.l_orderkey,MIN(l.l_suppkey) AS l_suppkey,COUNT(*) AS numwait
 FROM lineitem l
 WHERE l.l_receiptdate>l.l_commitdate AND l.l_suppkey IS NOT NULL AND l.l_orderkey >= 30000000 AND l.l_orderkey < 45000000
 GROUP BY l.l_orderkey
 HAVING MIN(l.l_suppkey)=MAX(l.l_suppkey)
 AND MIN(l.l_suppkey)=ANY(ARRAY(
 SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
 WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey))
 ORDER BY l.l_orderkey
) g JOIN orders o ON o.o_orderkey=g.l_orderkey
WHERE o.o_orderstatus='F'
AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=g.l_orderkey AND l2.l_suppkey<>g.l_suppkey)
GROUP BY g.l_suppkey)
UNION ALL
(SELECT g.l_suppkey,SUM(g.numwait) AS numwait
FROM (
 SELECT l.l_orderkey,MIN(l.l_suppkey) AS l_suppkey,COUNT(*) AS numwait
 FROM lineitem l
 WHERE l.l_receiptdate>l.l_commitdate AND l.l_suppkey IS NOT NULL AND l.l_orderkey >= 45000000
 GROUP BY l.l_orderkey
 HAVING MIN(l.l_suppkey)=MAX(l.l_suppkey)
 AND MIN(l.l_suppkey)=ANY(ARRAY(
 SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
 WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey))
 ORDER BY l.l_orderkey
) g JOIN orders o ON o.o_orderkey=g.l_orderkey
WHERE o.o_orderstatus='F'
AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=g.l_orderkey AND l2.l_suppkey<>g.l_suppkey)
GROUP BY g.l_suppkey)
) c JOIN supplier s ON s.s_suppkey=c.l_suppkey
GROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;
