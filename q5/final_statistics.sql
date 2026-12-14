CREATE STATISTICS stx_2024201568_q5_order_supplier (ndistinct, dependencies) ON l_orderkey, l_suppkey FROM lineitem;
ANALYZE lineitem;
