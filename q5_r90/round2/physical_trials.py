import sys,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from course_api import request,local_action
from experiment import sql,measure
phase=sys.argv[1]
q=ROOT/'candidate_parallel_dedup.sql'
def note(s):
 with (ROOT/'round2/PROGRESS.md').open('a') as f:f.write('\n'+s+'\n')
def snap(label):
 d=request('/api/v1/catalog?database=tpch_sf10',local=True)
 (ROOT/f'round2/{label}_catalog.json').write_text(json.dumps(d,indent=2))
 print([(x['index_name'],x['size']) for x in d['indexes'] if x['index_name'].startswith('idx_2024201568_')],flush=True)
 return d
def action(name,ddl):
 print(local_action('r2_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':ddl}),flush=True)
snap('before_'+phase)
action('drop_for_'+phase,'DROP INDEX idx_2024201568_q5_order_supplier')
if phase=='ff100':
 ddl='CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey,l_suppkey) WITH (fillfactor=100)'
elif phase=='include100':
 ddl='CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey) INCLUDE (l_suppkey) WITH (fillfactor=100)'
else:raise ValueError(phase)
try:action('create_'+phase,ddl)
except Exception as e:
 note(f'- {phase} 建索引失败：{e}。当前大索引已删除，需继续零索引测试或恢复。')
 raise
snap(phase)
measure('r2_'+phase,q,{'statement_timeout':'45000'},3)
m=json.loads((ROOT/f'runs/r2_{phase}/metadata.json').read_text())
note(f"- {phase}：后三次中位 {m['warm_median_ms']:.3f} ms；详见 runs/r2_{phase}，索引大小和构建 API 耗时单独保存。")
