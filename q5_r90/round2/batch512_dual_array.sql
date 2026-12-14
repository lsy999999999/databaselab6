WITH eligible_orders AS MATERIALIZED (
 SELECT o.o_orderkey,c.c_nationkey,n.n_name,
        (ROW_NUMBER() OVER (PARTITION BY c.c_nationkey ORDER BY o.o_orderkey)-1)/512 AS batch_id
 FROM region r JOIN nation n ON n.n_regionkey=r.r_regionkey
 JOIN customer c ON c.c_nationkey=n.n_nationkey
 JOIN orders o ON o.o_custkey=c.c_custkey
 WHERE r.r_name='ASIA'
 AND o.o_orderdate >= DATE '1994-01-01' AND o.o_orderdate < DATE '1995-01-01'
), batches AS (
 SELECT c_nationkey,n_name,batch_id,ARRAY_AGG(o_orderkey ORDER BY o_orderkey) AS orderkeys,
        MIN(o_orderkey) AS lo,MAX(o_orderkey) AS hi
 FROM eligible_orders GROUP BY c_nationkey,n_name,batch_id
), supplier_sets AS MATERIALIZED (
 SELECT s.s_nationkey,ARRAY_AGG(s.s_suppkey ORDER BY s.s_suppkey) AS supplierkeys
 FROM supplier s JOIN nation ns ON ns.n_nationkey=s.s_nationkey
 JOIN region rs ON rs.r_regionkey=ns.n_regionkey WHERE rs.r_name='ASIA'
 GROUP BY s.s_nationkey
), eligible_pairs AS MATERIALIZED (
 SELECT DISTINCT b.n_name,k.l_orderkey,k.l_suppkey
 FROM batches b JOIN supplier_sets ss ON ss.s_nationkey=b.c_nationkey
 JOIN LATERAL (
  SELECT l.l_orderkey,l.l_suppkey FROM lineitem l
  WHERE l.l_orderkey=ANY(b.orderkeys)
    AND l.l_orderkey >= b.lo AND l.l_orderkey <= b.hi
    AND l.l_suppkey=ANY(ss.supplierkeys)
  OFFSET 0
 ) k ON true
)
SELECT p.n_name,SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue
FROM eligible_pairs p JOIN LATERAL (
 SELECT l.l_extendedprice,l.l_discount FROM lineitem l
 WHERE l.l_orderkey=p.l_orderkey AND l.l_suppkey=p.l_suppkey OFFSET 0
) li ON true GROUP BY p.n_name ORDER BY revenue DESC;
