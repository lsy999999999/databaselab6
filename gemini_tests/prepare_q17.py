import harness,json,pathlib,ast
r=harness.ROOT/'q17'
idx=["CREATE INDEX idx_2024201568_q17_part_par ON part(p_partkey) INCLUDE(p_name,p_mfgr,p_type,p_comment) WHERE p_brand = 'Brand#23' AND p_container = 'MED BOX'"]
(r/'wide_indexes.json').write_text(json.dumps(idx,indent=2))
(r/'wide768.conf').write_text('''effective_cache_size = 3GB
jit = off
maintenance_work_mem = 512MB
max_parallel_workers = 2
max_parallel_workers_per_gather = 1
min_parallel_index_scan_size = 8kB
min_parallel_table_scan_size = 8MB
parallel_setup_cost = 0
parallel_tuple_cost = 0
random_page_cost = 1.1
shared_buffers = 768MB
work_mem = 32MB
''')
(r/'lateral_sum.sql').write_text((harness.LAB/'q17_ics/lateral_sum.sql').read_text())
(r/'array_sum.sql').write_text('''SELECT SUM(t.part_rev)/7.0 AS avg_yearly
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(x.ep) FILTER (WHERE x.qty<a.thresh) AS part_rev
 FROM (SELECT 0.2*AVG(l.l_quantity) AS thresh,
 array_agg(ROW(l.l_quantity,l.l_extendedprice)) AS items
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) a
 CROSS JOIN LATERAL unnest(a.items) AS x(qty numeric,ep numeric)
) t WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX';
''')
harness.stage('q17','gem_q17_wide768',idx,'wide768.conf')
for name in ['lateral_sum','array_sum']:
 harness.explain('q17','wide768_'+name,(r/(name+'.sql')).read_text())
s,_,_=harness.sql("SELECT json_agg(x) FROM (SELECT c.relname,pg_relation_size(c.oid) AS bytes,c.relpages FROM pg_class c WHERE c.relname='idx_2024201568_q17_part_par')x")
(r/'wide_index_size.json').write_text(s);print('Wide index size',s,flush=True)
