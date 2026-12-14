CREATE INDEX idx_2024201568_q5_customer_nation ON public.customer USING btree (c_nationkey, c_custkey);

CREATE INDEX idx_2024201568_q5_lineitem_cover ON public.lineitem USING btree (l_orderkey) INCLUDE (l_suppkey, l_extendedprice, l_discount);

CREATE INDEX idx_2024201568_q5_orders_1994 ON public.orders USING btree (o_orderkey) INCLUDE (o_custkey) WHERE ((o_orderdate >= '1994-01-01'::date) AND (o_orderdate < '1995-01-01'::date));
