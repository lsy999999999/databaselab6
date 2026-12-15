CREATE INDEX idx_2024201568_q21_late_order ON lineitem(l_orderkey,l_suppkey) WHERE l_receiptdate > l_commitdate
