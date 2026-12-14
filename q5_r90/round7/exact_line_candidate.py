import pathlib,sys,json,subprocess,time
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));sys.path.insert(0,str(out))
from course_api import request,local_action
from experiment import sql,measure
from official import submit,log
assert json.loads((root/'official_result_25_raw.json').read_text())['status'] in ['succeeded','failed','cancelled']
reg=json.loads((out/'candidates.json').read_text());best=json.loads((out/'START_BEST.json').read_text())
for n,it in reg.items():
 p=root/f'official_result_{n}_raw.json'
 if not p.exists():continue
 d=json.loads(p.read_text());r=d.get('result',{})
 if r.get('ok') and r['query_score']>best['official_score']:
  best['official_score']=r['query_score'];best['files']={'sql':it['sql'],'config':it['config']}
conf=(root/best['files']['config']).read_text();(out/'exact_line.conf').write_text(conf)
subprocess.run([sys.executable,str(root/'round4/prepare_config.py'),'r7_exact_line_base_config',str(out/'exact_line.conf')],check=True)
base=(root/'round3/double_initarray.sql').read_text();body=base[base.index('  FROM customer'):base.index('  GROUP BY')]
body=body.replace('li.l_suppkey = k.l_suppkey','li.l_suppkey = k.l_suppkey AND li.l_linenumber = k.l_linenumber')
q='''SELECT n.n_name,SUM(t.revenue) AS revenue
FROM (
 SELECT c.c_nationkey,SUM(li.l_extendedprice*(1-li.l_discount)) AS revenue
'''+body+''' GROUP BY c.c_nationkey
) t JOIN nation n ON n.n_nationkey=t.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
'''
(out/'exact_line.sql').write_text(q)
new='idx_2024201568_q5_order_supplier_inc_line';old='idx_2024201568_q5_order_supplier'
cat=request('/api/v1/catalog?database=tpch_sf10',local=True);(out/'before_exact_line_catalog.json').write_text(json.dumps(cat,indent=2))
assert {i['index_name'] for i in cat['indexes'] if i['index_name'].startswith('idx_2024201568_')}=={'idx_2024201568_q5_customer_nation',old,'idx_2024201568_q5_orders_1994'}
local_action('r7_exact_line_create','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':f'CREATE INDEX {new} ON lineitem(l_orderkey,l_suppkey) INCLUDE(l_linenumber)'})
local_action('r7_exact_line_drop_narrow','/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':f'DROP INDEX {old}'})
log('重新验证行号覆盖索引：保留最新小缓存/动态筛选，仅替换自建明细索引，使价格按明细主键即时精确读取，消除末端主键去重。该路线早期试过，本次是新底座复测，非全新方法。')
measure('r7_exact_line',out/'exact_line.sql',{'statement_timeout':'45000'},2)
# submit() rechecks exact Decimal and both course validators.
submit(26,'r7_exact_line','round7/exact_line.sql','round7/exact_line.conf')
log('行号覆盖索引正式复测结束；开始恢复最高分。')
