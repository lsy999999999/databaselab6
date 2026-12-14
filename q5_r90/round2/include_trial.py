import sys,pathlib,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import measure
local_action('r2_create_include90','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':'CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey) INCLUDE (l_suppkey)'})
s=request('/api/v1/catalog?database=tpch_sf10',local=True)
(root/'round2/include90_catalog.json').write_text(json.dumps(s,indent=2))
print([(x['index_name'],x['size']) for x in s['indexes'] if x['index_name'].startswith('idx_2024201568_')],flush=True)
measure('r2_include90',root/'candidate_parallel_dedup.sql',{'statement_timeout':'45000'},3)
