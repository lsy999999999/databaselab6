CREATE INDEX idx_2024201568_q17_part_filter ON public.part USING btree (p_partkey) WHERE ((p_brand = 'Brand#23'::bpchar) AND (p_container = 'MED BOX'::bpchar));
