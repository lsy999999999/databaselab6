CREATE INDEX idx_2024201568_q5_customer_nation ON customer (c_nationkey, c_custkey);

CREATE INDEX idx_2024201568_q5_orders_1994 ON orders (o_orderkey) INCLUDE (o_custkey)
WHERE o_orderdate >= DATE '1994-01-01' AND o_orderdate < DATE '1995-01-01';

CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey, l_suppkey);
