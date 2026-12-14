CREATE INDEX idx_2024201568_q5_orders_1994
ON orders (o_orderkey) INCLUDE (o_custkey)
WHERE o_orderdate >= DATE '1994-01-01'
  AND o_orderdate < DATE '1995-01-01';

CREATE INDEX idx_2024201568_q5_lineitem_cover
ON lineitem (l_orderkey) INCLUDE (l_suppkey, l_extendedprice, l_discount);
