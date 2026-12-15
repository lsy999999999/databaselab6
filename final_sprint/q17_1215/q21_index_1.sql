CREATE INDEX idx_2024201568_q21_late_supplier ON lineitem(l_suppkey,l_orderkey) WHERE l_receiptdate > l_commitdate
