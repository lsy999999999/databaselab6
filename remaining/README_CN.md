# 剩余两题：Q21、Q9（每题目标93+）

按用户要求直接以正式平台性能为依据，本机只进行索引/参数准备、预估计划和必要小数据语义验证。原Q5最高92.67、Q17最高92.50及复现材料保留；当前共享本机按正在优化题目切换。

- [Q21过程](../q21/WORK_LOG_CN.md)、[最新最高](../q21/LATEST_BEST.json)。
- [Q9过程](../q9/WORK_LOG_CN.md)、[最新最高](../q9/LATEST_BEST.json)。
- 公共资料与原文：research/；平台页面快照workspace.html、benchmark.html、leaderboard.html和plan-visualizer.html。排行榜仅参考成绩，不据此猜测他人SQL。

## 已确认的平台约束与预算

2vCPU/4GiB、512MiB共享内存；正式有效耗时=5次热运行中位数+(索引+统计建设)/200。公式以benchmark页为准：min(100,60*(log10(有效加速比)/log10(各题达标倍率))^1.5)。

按题目参考基线计算，Q21的93分需有效耗时约≤4.08746秒，100分约≤3.41486秒；Q9的93分约≤8.29090秒，100分约≤7.40370秒。精确边界随官方回执基线数值复核。

排行榜当前Q21最高100，13份100分记录；Q9最高100，6份100分记录。页面快照为查看时状态，会变化。

## 资料与迁移判断

1. Database Doctor《TPC-H Query 9 - Composite Key Joins and Pre-aggregation》：https://database-doctor.com/posts/tpch-q09 。复合连接键的基数误估、part条件向partsupp传播、国家编号先汇总再取名称是可迁移思路。原文例子用grey/lace，课程必须用green；不照搬其选择率/基数/得分。原文25×7误写125，应为175，已按算术修正。保持原本复合键两个等式，不能为了好估算省略其中一个；国家同名时最终按名称再次汇总。
2. DuckDB相关子查询说明：https://duckdb.org/2023/05/26/correlated-subqueries-in-sql.html 。去相关思想可借鉴，但其引擎自动生成的特殊连接不等于PG17能直接执行相同方案。
3. PG17并行计划：https://www.postgresql.org/docs/17/parallel-plans.html 。并行驱动扫描、共享哈希与非并行内侧必须区分；计划里出现Gather也不意味着所有大工作都并行。
4. PG17 EXISTS/NOT EXISTS：https://www.postgresql.org/docs/17/functions-subquery.html 。Q21的“有另一供应商”和“没有另一迟到供应商”须分别保留；同一供应商多条迟到明细仍应逐行计数。

平台“可视化执行计划”读取本机连接器的EXPLAIN/ANALYZE后用PEV2显示；官方任务回执当前主要给分数和计时。诊断可借助同样的计划数据，但不把本机耗时拿来排名；正式成绩由云端决定。

## 最终结果（2026-12-10）

Q21=97.18，Q9=96.63，均通过官方正确性并达到93目标。完整入口[RESULTS_CN.md](RESULTS_CN.md)，系统解释[PLAN_GUIDE_CN.md](PLAN_GUIDE_CN.md)，核验[FINAL_CHECKS.json](FINAL_CHECKS.json)。全部新官方共4次均已结束；当前共享本机保留Q9最佳。
