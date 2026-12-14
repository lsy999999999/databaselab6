# Q5 候选思路复核与官方文档检索

日期：2026-12-09。用户要求分析五个想法、所贴执行计划及两张 PEV2 截图，并允许上网查找思路。本轮只读取已有证据、查询公开资料和维护文档；没有恢复数据库调优、建删索引、性能测试或正式提交。正式最高分仍为 81.87。

## 文件位置

- 当前最佳 SQL：`/Applications/数据库概论/lab6/q5_r90/candidate_parallel_dedup.sql`
- 当前最佳参数：`/Applications/数据库概论/lab6/q5_r90/parallel_dedup.conf`
- 完整提交清单（含索引）：`/Applications/数据库概论/lab6/q5_r90/parallel_dedup_manifest.yaml`
- 官方成绩：`/Applications/数据库概论/lab6/q5_r90/official_result_6_raw.json`

## 用户提供的计划与截图说明了什么

截图 Query 为原始六表 Q5，贴出的执行计划使用 `idx_2024201568_q5_lineitem_cover`，JIT 关闭、2 个工作进程，执行 5500.58 ms。它是覆盖索引路径，不能作为当前 81.87 分自连接去重 SQL 的执行计划。

PEV2 将 lineitem 耗时显示为 4.568 秒（83%），说明优先应优化明细访问。并行节点耗时有重叠，截图各类节点百分比不可相加，也不能把 83% 当作精确、可直接相减的串行耗时预算。

- 亚洲客户的 1994 年订单：152257 × 3 = 456771。
- 明细索引探测：456771 次，每次平均约 4 行；约 182.6 万条候选明细，最终约 7.3 万条符合供应商同国条件。
- 明细索引 `shared read=233347`，按 8 KiB 页折算约 1.78 GiB 的数据库缓冲区读取量。这不是唯一页数，也不等于物理磁盘读取量；可能从操作系统缓存获得。同一页也可能重复计数。
- 总排序和汇总不是该覆盖索引路径的主要瓶颈。是否主要等待存储、缓存搬运还是 CPU/调度，不能只靠这份无 I/O timing 的计划确定。

## Idea 1：订单级 EXISTS 后读取订单全部明细

**值得优先做一个 SQL 对照，但收益理由需要修正。** 语义上可行：EXISTS 仅筛出至少有一条合格明细的订单，第二次读取必须仍按供应商同国条件筛选后求和。不能把 EXISTS 成立误当作该订单所有明细都合格。

真实第六轮本地计划 `runs/parallel_dedup_narrow/warm_2.json` 显示，自连接输出 72989 行，按明细主键去重后 72985 行，只多出 4 行。因此没有严重重复放大；仍存在对全部约 7.3 万行排序和分组的算子成本，但仅消除重复行数量本身不可能带来巨大收益。

约 85% 无匹配订单是分布假设下的估算，约 6.88 万命中订单不是本轮已核实统计。对于无匹配订单，EXISTS 仍须检查该订单的全部候选明细。在每单固定 4 行、独立命中概率 4% 的简化模型里，短路扫描期望为 1+0.96+0.96²+0.96³≈3.766 行，只比 4 行少约 5.8%；不是少读 85% 的第一阶段索引数据。

收益可能来自省掉去重、按订单集中取价格；代价是命中订单的全部明细都要再次读取、再次检查供应商，而且可能增加主键索引工作集。每单所有明细一定在同一堆页并无保证，连续装载也会跨页。EXISTS 也不保证生成预期的参数化短路扫描或保留并行，必须核对实际计划。

## Idea 2：单键 INCLUDE 与 fillfactor=100

**拆成两个独立实验；先测现有双列索引仅改 fillfactor。**

PG17 官方文档明确：静态表可考虑 fillfactor=100；B-tree 默认 90。若叶页占主导且其他因素不变，叶页数量有约 10% 的下降空间，但整体文件大小、树高度和建设耗时不保证同比降低。[1]

单键 `(l_orderkey) INCLUDE(l_suppkey)` 并不必然优于 `(l_orderkey,l_suppkey)`：两列仍都存于叶页；当前复合索引的上层也可通过 suffix truncation 省略尾键；含 INCLUDE 的 B-tree 不使用 deduplication；l_suppkey 变为非键后不能作为定位索引范围的条件，对当前第二次精确查订单/供应商有潜在损失。[1][2] 可能减少排序比较，但扫描基表、排序搬运和写盘成本仍在，必须实际测建设时间。

`maintenance_work_mem=512MB` 已经启用。课程接口此前明确拒绝 `max_parallel_maintenance_workers`，证据在 `parameter_support_maintenance.txt`，不能直接把它加入正式配置。PG17 默认值为 2，不代表课程云端的实际值或一定启动 2 个工人。[3]

即使总索引建设时间减少 10%，约只省 104.368×10%/200≈0.052 秒摊销；当前距离 90 尚差约 0.512 秒，不能仅凭减少写盘成本预期直接达标。缓存收益需另测。

## Idea 3：1994 年订单局部索引按订单号排序

**已经采用，不是尚未尝试的变化。** 当前清单中正是：

```sql
CREATE INDEX idx_2024201568_q5_orders_1994
ON orders (o_orderkey) INCLUDE (o_custkey)
WHERE o_orderdate >= DATE '1994-01-01'
  AND o_orderdate < DATE '1995-01-01';
```

PG17 保证并行 B-tree 扫描在每个 worker 内按索引顺序返回，不保证多个 worker 合起来全局严格升序。后续连接方式也影响顺序；普通索引不会自动按键重新排列堆表。[4]

## Idea 4：不新建 lineitem 索引

**可做一次有针对性的上限摸底，先验胜算低于省去摊销的算式看起来那么高。** 目标应按客户/订单实际建索引耗时算：热运行 ≤2.111560−剩余建索引耗时/200，不预先认定剩余摊销 <0.02 秒。

主键只含订单号、行号；供应商号、价格、折扣都需要从数据表取得。于是可能从只对约 7.3 万条合格明细取数据，变成对约 182.6 万条候选明细取数据。按订单集中访问可能缓解，但“3.6GB 刚好放进 4GB”不是充分论据：还要容纳数据库进程、共享缓存、其他表/索引、哈希和操作系统开销，且实际访问页数尚未核实。

`effective_io_concurrency=200` 在 PG17 文档中明确只影响 bitmap heap scans，不能直接给当前普通 Index Scan / Index Only Scan 提供这种异步预读收益。[3] Merge Join 还可能扫描日期筛选间隙中的大量 lineitem 键，不能假定天然优于稀疏探测。

## Idea 5：参数微调

1. 当前最佳已经使用 `max_parallel_workers_per_gather=1`，全局 `max_parallel_workers=2`。1 与 2 值得在定型 SQL 上交替对照；Leader 还要收集/汇总，不能仅按“进程数等于核数”断定胜负。[4]
2. JIT on/off 已测过多种旧候选，但最终第六轮没有做严格配对。该最终 SQL 的三个本地热计划 JIT Total 分别为 42.038、26.845、40.901 ms；不是预设的 100–300 ms。这些是本地计划报告的汇总数，不是云端编译时间，不能简单从并行总时间中扣除。
3. `parallel_setup_cost`、`parallel_tuple_cost`、`random_page_cost` 影响优化器选计划，不会让同一个执行计划本身免费加速。当前已经是并行索引计划，全部设 0 没有必然收益。1.1 与当前 0.5 的比较应先看计划是否改变。[5]

## 网上查到的新增候选：有序小批次键值查找

PG17 发布说明列出 B-tree 对一组值（例如常量 IN 列表）查找的改进。[6] 可研究把符合条件的订单按订单号分成数百到数千个键的小批次，以 `= ANY(...)` 驱动索引，尝试减少 45.7 万次逐订单重新定位和叶页反复访问。

这不是已经验证的加速：之前已有全体约 45 万键或整国大数组失败记录，不能重新包装为新成功方案。新问题仅是“有序、有限批次”是否能控制中间结果、保留合适的索引路径并实际触发 PG17 的收益。运行时构造的数组不能仅凭发布说明中的常量 IN 例子就保证受益。也可能因排序、批处理、重复供应商检查或失去并行更慢。

如后续恢复实验，建议顺序：当前索引上的 EXISTS SQL 对照 → 当前双列索引仅改 fillfactor=100 → 有序小批次筛选实验 → 无明细新增索引的定向摸底 → 对有希望的定型 SQL 做 JIT/并行数交替复测。单键 INCLUDE 应与双列索引在相同填充率下另做比较。每次只改变一个因素，先验证结果，再比较包含建设成本的总时间。

## 公开资料与读取记录

本轮读取的是 PostgreSQL 17 官方版本文档；文本副本和取回时间保存在 `research/`，清单为 `research/sources.json`。

1. [CREATE INDEX：INCLUDE、fillfactor、并行建设](https://www.postgresql.org/docs/17/sql-createindex.html)
2. [Index-Only Scans and Covering Indexes：suffix truncation、表达式索引限制](https://www.postgresql.org/docs/17/indexes-index-only-scans.html)
3. [Resource Consumption：effective_io_concurrency、并行维护参数](https://www.postgresql.org/docs/17/runtime-config-resource.html)
4. [Parallel Plans：索引扫描顺序、连接与汇总](https://www.postgresql.org/docs/17/parallel-plans.html)
5. [Query Planning：代价参数只改变估计](https://www.postgresql.org/docs/17/runtime-config-query.html)
6. [PostgreSQL 17 Release Notes：B-tree 多值查找改进](https://www.postgresql.org/docs/17/release-17.html)
