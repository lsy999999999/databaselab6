CREATE INDEX idx_2024201568_q17_part_filter
ON part (p_partkey)
WHERE p_brand = 'Brand#23'
  AND p_container = 'MED BOX';
