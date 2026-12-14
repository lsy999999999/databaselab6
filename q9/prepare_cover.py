import sys,pathlib,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'remaining'))
from common import set_indexes,log
root=pathlib.Path(__file__).resolve().parent
idx=json.loads((root/'indexes_v1.json').read_text())
idx.append('CREATE INDEX idx_2024201568_q9_line_cover ON lineitem(l_partkey,l_suppkey) INCLUDE(l_orderkey,l_extendedprice,l_discount,l_quantity)')
(root/'indexes_v2.json').write_text(json.dumps(idx,indent=2))
log('tpch_q9','预估计划发现不建明细覆盖索引会对约326万绿色零件明细做随机堆访问；early_partsupp还会串行扫约6000万行。决定新增明细覆盖索引，用建设/200换取减少重复随机读取，云端验证。这里只看估算计划，未在本地跑耗时。')
set_indexes('tpch_q9','q9_v2_cover',idx)
