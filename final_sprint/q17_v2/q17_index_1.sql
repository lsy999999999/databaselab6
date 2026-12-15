CREATE INDEX idx_2024201568_q17_part_par ON part (p_partkey) INCLUDE (p_name, p_mfgr, p_type, p_comment) WHERE p_brand = 'Brand#23' AND p_container = 'MED BOX'
