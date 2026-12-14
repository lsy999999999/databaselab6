# Q5：课程课件、公开方法与第二轮实测
更新时间：2026-12-09 01:35:02（北京时间）

## 结论与阅读入口

用户授权阅读上级目录课件、检索类似题目的公开解法并继续实测。第六轮正式最佳81.87是本轮起点；目前正式最高 **83.49**，目标90 尚未达成。官方结果见下表；当前状态以 ../LATEST_BEST.json 为准。未通过实测的想法不记作收益。
完整过程：[实时记录](PROGRESS.md)；全历史：[WORK_LOG_CN.md](../WORK_LOG_CN.md)；初始思路审查：[IDEA_REVIEW_CN.md](../IDEA_REVIEW_CN.md)。

## 课件如何用到了本题

| 课件 | 页码 | 本轮用途 |
|---|---|---|
| 第9章 关系数据库存储管理 | 49–64 | 区分堆表、聚簇与 B-tree；不把订单号索引有序误认为每单明细必在同一堆页 |
| 第10章 关系查询处理和查询优化 | 25–26、33、41 | 把45.7万次索引探查、匹配键数量与回表成本拆开分析 |
| 同上 | 32、34、78–80 | 验证排序成本、哈希小表、提前筛选与投影、物化引起的并行损失 |
| 第3章 SQL Part2(1) | 47–51 | 验证 EXISTS 半连接思路与实际执行顺序 |

按演示顺序提取的全文已存 ../research/course_slides/，原课件未修改。

## 找到的公开方案

1. [Database Doctor：TPC-H Query 5 — Transitive Closure and Join Order Dependencies](https://database-doctor.com/posts/tpch-q05)。有针对本题的实际计划和连接顺序分析；主要有效思想是先过滤客户/订单及向供应商传播地区条件。我们的最佳方案已采用主干筛选，本轮另测供应商提前过滤。文章末尾手写 SQL 把同国条件变为同地区供应商集合，遗漏 c_nationkey=s_nationkey，不能原样提交。本轮所有候选均保留同国条件。
2. [pganalyze：PostgreSQL 17 更快的 B-tree IN/ANY 扫描](https://pganalyze.com/blog/5mins-postgres-17-faster-btree-index-scans)。启发有限大小的有序订单数组批次；本题实测受排序、串行物化和回表拖累，没有复现文章其他负载的收益。
3. [PostgreSQL Wiki：TPC-H](https://wiki.postgresql.org/wiki/TPC-H)。并行与列存资料；固定课程镜像下不能把外部引擎结果当作可直接提交方案。
4. [PG17 CREATE INDEX](https://www.postgresql.org/docs/17/sql-createindex.html)、[Index-Only Scans](https://www.postgresql.org/docs/17/indexes-index-only-scans.html)、[Parallel Plans](https://www.postgresql.org/docs/17/parallel-plans.html)。核实 INCLUDE/去重、并行限制和 fillfactor。PG 本身支持的功能不等于课程接口允许；本轮 fillfactor 被接口拒绝。

## 本地实测全集

首次运行单列；后续1次属于筛选，后续3次才报告中位数。实验依次运行，无本地性能测试相互重叠。

| 实验 | 首次(ms) | 后续次数 | 后续中位数(ms) | 状态 |
|---|---:|---:|---:|---|
| r2_batch512_dual_array | — | 0 | — | ERROR:  canceling statement due to statement timeout |
| r2_batch512_hash_supplier | 20426.892 | 1 | 15171.369 | 完成 |
| r2_best_baseline | 9849.278 | 3 | 3178.744 | 完成 |
| r2_exists_orders | 14752.093 | 1 | 11688.217 | 完成 |
| r2_exists_orders_hashed | 9860.226 | 1 | 7164.235 | 完成 |
| r2_exists_prefiltered | 9727.817 | 1 | 10685.036 | 完成 |
| r2_group_nationkey | 6135.563 | 1 | 12874.409 | 完成 |
| r2_include90 | 10783.222 | 3 | 11915.360 | 完成 |
| r2_narrow_costs | 11129.326 | 1 | 10093.067 | 完成 |
| r2_narrow_jitoff | 7576.986 | 1 | 13529.995 | 完成 |
| r2_narrow_recheck | 12977.643 | 1 | 8552.347 | 完成 |
| r2_narrow_workers2 | 11392.016 | 1 | 12732.752 | 完成 |
| r2_supplier_inline | 13590.943 | 1 | 13390.031 | 完成 |
| r2_supplier_push | 5609.123 | 1 | 5762.218 | 完成 |
| r2_zero_bounds1 | 37544.458 | 1 | 35743.072 | 完成 |
| r2_zero_sorted1 | — | 0 | — | ERROR:  canceling statement due to statement timeout |

### 五项用户思路的判断

1. **订单级 EXISTS**：普通、哈希供应商集合、先筛亚洲订单、物化等形态都检查了计划；前三种实际运行更慢，另一物化形态预计全扫描明细构建巨大半连接，保存计划后未执行。主要问题是过滤位置和并行限制；EXISTS 语法本身不能保证“先只读索引筛掉订单”。
2. **fillfactor 与 INCLUDE**：fillfactor=100 被课程接口拒绝，没有绕过；允许的单键 INCLUDE 已建成并测3次，1286MB，对照双键1285MB。其价格回表只能按订单查找，再过滤供应商，每次额外过滤约4行。不能声称 INCLUDE 一定更小更快。
3. **按订单号排序的1994局部索引**：第六轮已经采用，本轮无需重复建设。显式排序再回表另测，但首轮45秒超时；排序顺序不能消除读取明细页的成本。
4. **零明细新索引**：保留两小索引、使用课程原有主键，后续35743.072ms。省构建费与增加回表的交换在本机不划算。
5. **参数对照**：JIT on/off、worker1/2、parallel costs=0/random_page_cost=1.1/effective_io_concurrency=200均筛选。关键连接结构未改变；PG17 I/O concurrency主要作用于 bitmap heap scan，本题普通索引计划没有直接收益保证。当地负载漂移明显，不把单次快慢当稳定参数排名。

### 新增方法

- 供应商地区预筛：物化版本后续5762.218ms，内联13390.031ms；额外连接/哈希与并行退化抵消筛选收益。
- 512订单/批的 ANY：双数组版选择主键并在45秒超时；单数组确实用了窄索引、896次批查找，但后续15171.369ms，排序/物化/串行开销较大。
- 国家编号先汇总：把宽国家名移出主要数据流，最后关联名称并再次按名称汇总，保留同名国家的原语义；已核对精确金额并送第7次正式评测。

## 测量局限

同一原最佳 SQL 在本轮开始后续三次中位3178.744ms，恢复同样索引后单次8552.347ms；期间系统负载均值观测13.71/10.09/8.37。没有关闭用户其他应用。不同时间段的候选不能视为严格配对对照；本地只用于发现计划结构和筛选，官方回执才是分数依据。第6轮与后续轮也可能分到不同云端节点，微小分差不能单独归因于一个改动。
INCLUDE本机建索引API墙钟63.152秒，仅供过程记录，不替代正式构建计分。所有超时、拒绝、慢版本和原始计划保留。

## 正式评测

| 轮次 | 方案 | 节点 | 热中位(s) | 建索引(s) | 有效(s) | 分数 |
|---|---|---|---:|---:|---:|---:|
| 6 | 原最佳：窄双键+并行取价格+主键去重 | judge-class1 | 2.101337 | 104.368 | 2.623177 | 81.87 |
| 7 | 先按国家编号汇总 | judge-class1 | 2.033878 | 104.377 | 2.555763 | 82.84 |
| 8 | 国家编号汇总，JIT off | judge-class3 | 1.992573 | 103.647 | 2.510808 | 83.49 |

90分需要有效耗时≤2.111560秒。当前最佳有效耗时2.510807565秒，仍差0.399247699秒。沿用当前构建成本时，热运行必须≤1.593325301秒。当前新路线尚未提供足够收益，目标尚未达到。

## 文件位置

原最佳 SQL：[candidate_parallel_dedup.sql](../candidate_parallel_dedup.sql)。配置：[parallel_dedup.conf](../parallel_dedup.conf)。
第7轮 SQL：[group_nationkey.sql](group_nationkey.sql)。清单、逐金额一致性、提交回执和最终官方回执保存在上级 q5_r90 目录。
当前最终最佳与恢复状态以 [LATEST_BEST.json](../LATEST_BEST.json) 为准。
