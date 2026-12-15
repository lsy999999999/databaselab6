CREATE INDEX idx_2024201568_q5_orders_1994 ON orders (o_orderkey) INCLUDE (o_custkey) WHERE o_orderdate >= '1994-01-01' AND o_orderdate < '1995-01-01'
