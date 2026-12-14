from pathlib import Path
p=Path(__file__).resolve().parent
base=(p.parent/'round2/group_nationkey.sql').read_text()
supplier='''(
    SELECT sp.s_suppkey,sp.s_nationkey
    FROM supplier sp
    JOIN nation sn ON sn.n_nationkey=sp.s_nationkey
    JOIN region sr ON sr.r_regionkey=sn.n_regionkey
    WHERE sr.r_name='ASIA'
    OFFSET 0
  )'''
(p/'supplier_barrier.sql').write_text(base.replace('JOIN supplier s ON','JOIN '+supplier+' s ON'))
sub='''AND s.s_nationkey IN (
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    )'''
(p/'supplier_semifilter.sql').write_text(base.replace("WHERE r.r_name = 'ASIA'","WHERE r.r_name = 'ASIA'\n    "+sub))
# Force a small supplier-side hash input without duplicating the customer-side join graph.
supplier_in='''(
 SELECT sp.s_suppkey,sp.s_nationkey FROM supplier sp
 WHERE sp.s_nationkey IN (
  SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
  WHERE sr.r_name='ASIA'
 ) OFFSET 0
)'''
(p/'supplier_semibarrier.sql').write_text(base.replace('JOIN supplier s ON','JOIN '+supplier_in+' s ON'))
(p/'PROGRESS.md').write_text('''# Q5 第三轮：修正公开方案并继续优化

起点：官方83.49；用户要求补回同国条件后继续按公开文章思路优化。

前轮内联供应商过滤被优化器展开后出现大哈希、物化版本阻碍并行。本轮分别尝试 OFFSET 0 的子查询边界、IN 半连接地区筛选及二者组合，保留客户/供应商同国等式和现有国家编号汇总。
不改物理索引；先观察是否真正建立约2万行供应商哈希，并保持45.7万订单键筛选与价格读取并行。
''')
