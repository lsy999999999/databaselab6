# 《数据库系统概论》实验六　数据库查询性能调优实验报告

姓名　刘师妤　　学号　2024201568　　教学班　class03（平台编号）　　日期　2026 年 12 月 15 日

实验使用 PostgreSQL 17.11 和 TPC-H SF10，容器限额为 2 vCPU、4 GiB 内存、512 MiB 共享内存。本机为 Apple M5、24 GiB 内存、macOS 26.5.2，Docker 客户端 29.3.1、服务端 29.8.0。详见[环境记录](环境配置记录.txt)。

## 官方成绩

[DBQO 平台](https://8.136.128.239)上四题均超过 60 分线，留存的四份最高分回执合计 **384.68 / 400**。表中时间均为秒。每题热运行取五次中位数，另加索引与统计构建时间之和的 1/200，得到有效耗时。有效加速比为官方基线除以有效耗时。本表四轮统计构建时间均为零。

| 题目 | 官方基线 | 热中位 | 建索引 | 有效耗时 | 有效加速比 | 最高分 |
|---|---:|---:|---:|---:|---:|---:|
| [Q5](final_sprint/q5/baseline_receipt.json) | 73.403864 | 1.451344 | 103.594491 | 1.969316 | 37.27× | 92.67 |
| [Q17](final_sprint/q17/baseline_receipt.json) | 50.744620 | 0.076043 | 0.860691 | 0.080346 | 631.57× | 93.79 |
| [Q21](final_sprint/q21/baseline_receipt.json) | 153.683658 | 2.774113 | 159.771207 | 3.572969 | 43.01× | 98.22 |
| [Q9](gemini_tests/q9/official_result_1_raw.json) | 81.319415 | 6.286449 | 164.536889 | 7.109133 | 11.44× | 100.00 |

> 待插入平台最终成绩总览截图。表中题号链接到对应的原始评测回执。

## 一、基线执行计划与瓶颈

### Q5　最终只有五行，为什么要写出约 1 GiB 临时数据？

Q5 计算 1994 年亚洲各国的销售收入，要求客户和供应商同国。每条明细的收入为价格乘以一减折扣。最有选择性的条件分布在不同表上，读取明细时还不知道对应客户和供应商是否同国。

[本地基线计划](q5/runs/baseline/warm_2.json)中，顺序扫描读出 59,986,052 行明细。订单表按日期过滤后输出 2,275,919 行，客户表输出 1,500,000 行。两张哈希表都分成了 16 批，整条计划累计写出 131,417 个临时块，按 8 KiB 折合约 1.00 GiB。最终进入排序的收入明细只剩 72,985 行。由此提出两个可分别验证的假设。增加工作内存能减少哈希分批，提前筛选订单和供应商能减少读取价格、折扣的次数。

### Q17　同一种零件的平均数量算了多少次？

Q17 对指定品牌、包装的每一种零件，找出数量严格小于该零件平均数量 20% 的明细，合计金额后除以 7。[本地基线计划](q17/runs/baseline/warm_1.json)筛出 2,044 种零件，外层仍扫描近 6,000 万行明细。相关子查询中的聚合执行了 61,385 次，每次通过内置索引平均读取约 31 行。相同零件的平均值被重复计算了约 30 次。

如果按零件组织计算，内层查询只需执行约 2,044 次。这里有一个正确性约束，必须先用该零件的全部明细计算平均值，再筛选小数量。提前去掉大数量会改变阈值。

## 二、四题最终方案

各题采用独立的数据库状态。附录列出每题签名清单中的索引 DDL、匹配的查询与配置文件。下文执行计划来自本地诊断，得分来自云端。

### Q5　把读金额推迟到同国条件成立之后

分别从国家表和地区表生成亚洲国家编号集合，预筛客户与供应商。客户索引以国家编号开头，订单局部索引只含 1994 年的订单，以订单号排序并携带客户号。连接后得到 456,771 个候选订单。随后用窄索引 `(l_orderkey, l_suppkey)` 查供应商，通过同国条件后才回表取金额。[本地计划](q5_r90/round6/diagnostics/baseline_2.plan.json)中，第一次明细索引扫描执行 456,771 次，取金额的扫描执行 72,985 次，客户哈希表只用一批，整条计划未写临时块。

同一订单可能向同一供应商购买多条明细。以订单号和供应商号自连接会产生重复副本。实际汇聚了 72,989 行，比真实明细多 4 行。按国家编号、订单号、行号分组，对同一明细的相同收入取 MAX 只保留一次，再逐级求和。直接对收入去重会误删金额相同的不同明细。

最终配置采用 16 MB 共享缓冲、64 MB 工作内存和每个 Gather 最多 1 个工作进程。另一次[宽覆盖索引对照](final_sprint/REPORT_CN.md)把价格和折扣放入索引，省去了回表和自连接，但索引由约 1,285 MB 增至 2,319 MB。建索引多花 31.076 秒，摊销多约 155.38 毫秒，热中位也多了 42.58 毫秒，得分降至 89.01。两轮节点不同，能据此比较整体方案，无法分离索引宽度的独立影响。

### Q17　按零件读取一次明细

用品牌与包装条件建立零件局部索引，通过 LATERAL 为每个零件调用一次子查询，复用课程自带的明细零件号索引。每次调用只处理一个零件，因此 `AVG(...) OVER ()` 的窗口恰好覆盖该零件的全部明细。先在窗口外过滤，再合并各零件收入。

最终采用 768 MB 共享缓冲、32 MB 工作内存。局部索引额外包含四列以增加索引页数，配合降低并行扫描门槛，尝试让优化器并行读取零件。[计划复核](final_sprint/review_1214/REVIEW_CN.md)显示 Gather 仅覆盖零件扫描，明细查找与窗口运算仍在上方。该组合得到 93.79 分，现有对照无法证明额外包含列单独提高了性能。该轮预热用时 13.507 秒，76.043 毫秒的热中位只反映重复运行表现。

### Q21　用两个列顺序分别回答两个问题

先找沙特供应商的迟到明细，再检查订单已完成、存在其他供应商且没有其他供应商迟到。按供应商编号计数，最后合并同名供应商并取前 100 名。保留每条符合条件的迟到明细，避免把一张订单中的多条记录误计为一次。

两条明细索引都只包含迟到行。以供应商号开头的索引负责找候选，以订单号开头的索引负责查同单迟到冲突。已完成订单另建局部索引。判断是否存在其他供应商时，对方可以准时交货，必须查完整明细，故复用原主键。采用 32 MB 共享缓冲、64 MB 工作内存。

[旧方案](q21/official_result_3_raw.json)热中位 2.719175 秒，较最高分方案快 54.938 毫秒，但建设多花 30.284 秒，摊销多 151.419 毫秒。换用局部索引等调整后，有效耗时净降 96.481 毫秒，得分从 97.18 提高到 98.22。

### Q9　先按编号和年份汇总利润

先从名称含 green 的零件局部索引找到目标零件。通过零件号与供应商号共同关联供应成本和明细，保留这两个连接条件才能对应到正确的供货价格。明细覆盖索引提供订单号、价格、折扣和数量，另两条覆盖索引提供供应成本和订单日期。利润为折后收入减去供应成本乘数量。

内部按供应商所在国家编号与整数年份分组，减少参与分组的字段宽度。最后接入国家名，按名称、年份再次聚合以兼容同名国家，并恢复年份输出类型。将共享缓冲调至 1 GB，工作内存保留 64 MB。相较[首轮](q9/official_result_1_raw.json)，热中位从 6.983032 秒降至 6.286449 秒，得分从 96.63 提高到 100。两轮同时改变了年份表达式和共享缓冲，不能单独归功于其中一项。

## 三、Q5 单方法与组合对照

本地各阶段先执行一次，再测三次，取后三次中位数。没有清空操作系统缓存。下表采用早期同一组逐订单查询和两条覆盖索引，便于考察不同手段叠加后的变化。这组组合与最终的窄索引方案不同。

| 阶段与本地计划 | 热中位（秒） | 本地查询加速 | 建索引 / 统计（秒） | 本地有效加速 | 官方分 | 计划特征 |
|---|---:|---:|---|---:|---:|---|
| [原始基线](q5/runs/baseline/warm_2.json) | 48.372 | 1.00× | 0 / 0 | 1.00× | — | 明细全扫，两张哈希表各 16 批 |
| [仅参数](q5/runs/parameters_only/warm_2.json) | 30.772 | 1.57× | 0 / 0 | 1.57× | — | 并行全扫，哈希单批，临时写入清零 |
| [仅 SQL](q5/runs/sql_only/warm_1.json) | 53.295 | 0.91× | 0 / 0 | 0.91× | — | 逐订单执行 456,771 次 Index Scan |
| [仅两条索引](q5/runs/indexes_only/warm_1.json) | 15.530 | 3.11× | 缺测 / 0 | — | — | Index Only Scan 仍读近 6,000 万行 |
| [SQL、两索引与参数](q5/runs/combined_lookup/warm_2.json) | 6.020 | 8.03× | 缺测 / 0 | — | — | 同样 456,771 次，改走 Index Only Scan |

[原始记录](q5/实验记录.txt)中，订单索引约耗时 10.18 秒，明细索引创建请求在客户端超时，之后确认建成，完整建设时间缺测。表中横线表示没有对应测量或独立官方回执。正式组合方案的官方热中位为 1.451344 秒，有效加速 37.27 倍，得分 92.67，采用本文开头的官方基线单独计算。

单独改写 SQL 缩小了候选集合，仍需为大量明细读取表中金额。单独建索引减少了读取的列数，扫描行数依然很高。组合方案同时利用逐单查找和覆盖索引，保留约 183 万条明细参与后续判断。单独调参也使临时写入消失，但依旧要扫描全表。这解释了为什么三种手段叠加能比其中任意一项单独使用更快。仅 SQL 的三次耗时在 28.16 至 63.36 秒之间，不能依据中位数断言它每次都会变慢。

在 4 GiB 内存限制下，工作内存会被多个执行节点和进程分别使用，并行哈希还可能使用动态共享内存。考虑到 512 MiB 的共享内存限额，判断是否继续增加内存时，应检查哈希批数、临时读写和工作进程数。最佳 Q5 计划已没有临时写入，继续增加工作内存缺乏直接依据。

## 四、大模型辅助调优

本次使用外部 ChatGPT 讨论 Q5，通过多轮对话提供 SQL、候选计划、计时和带缓冲区信息的诊断结果。以下为提问原文节选。

> 我在想其实这个数据其实和执行顺序有很大的关系，还有，我们尝试自链接的位置是不是也很重要，就是什么位置去执行，用什么参数去执行，都会很重要，我们现在还有没有尝试的吗（我感觉是不是类似于笛卡尔积我们暴力枚举一下做法去重）。

模型建议改变连接顺序和分支数量，随后根据每段索引访问次数调整订单号边界。对话中记录的同组本地中位数为原方案 1,796.828 毫秒，四段的两个版本分别为 1,998.243 和 2,162.230 毫秒，两段版本为 2,363.881 毫秒。四段方案中，每段首次明细探测次数在 114,115 至 114,277 之间，极差只有均值的 0.14%。取金额的次数在 18,031 至 18,396 之间，极差约占均值的 2.00%。其中一个四段计划出现四次 Gather 和重复的哈希构建。进一步微调边界无法消除这些重复工作。

后续 8.63 秒的查询只计算候选分界点，不能与完整 Q5 的运行时间比较。模型提出订单可能按日期访问，因而建议额外排序。核对 DDL 后发现，日期用于选择进入局部索引的记录，索引键是订单号。最高分方案的本地诊断计划已正向扫描这条索引，客户哈希只有一批。并行连接后未必保持全局有序，但也没有证据显示订单按日期随机跳转。额外排序的收益仍待验证。

模型的另一条建议是减少 Q21 的索引建设成本。[实际结果](gemini_tests/REPORT_CN.md)节省约 30 秒，低于预估的 55 至 65 秒，但足以抵消热运行的退步。对这类建议，可以分别记录预期改变的计划节点、实测访问量和最终摊销成本，再判断预测中的哪一部分成立。

## 五、实验总结

Q17 的主要收益来自把重复计算的单位从明细改成零件。Q5 表明，即使索引扫描次数完全相同，是否需要回表也会改变方案的实际代价。Q21 则说明只按热运行时间排序会选错方案。今后评估新索引时，可以先把建设时间换算成每次查询的成本。本实验每增加 1 秒建设时间，就需要在热运行中至少节省 5 毫秒才能抵消。对于已经达到毫秒级的 Q17，这一约束尤其重要。

## 附录　四题最高分的独立复现材料

各节仅列本题新增索引，课程内置索引保留。查询、索引与配置应按题分别使用。切换题目后核对实际索引和生效参数，避免其他题的索引进入本题建设成本。

### Q5

[查询](final_sprint/q5/baseline.sql) · [参数](final_sprint/q5/baseline.conf) · [官方回执](final_sprint/q5/baseline_receipt.json)

```sql
SELECT n.n_name, SUM(totals.revenue) AS revenue
FROM (
 SELECT hits.c_nationkey, SUM(hits.line_revenue) AS revenue
 FROM (
  SELECT c.c_nationkey, li.l_orderkey, li.l_linenumber,
         MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue
  FROM customer c
  JOIN orders o ON o.o_custkey = c.c_custkey
  JOIN lineitem k ON k.l_orderkey = o.o_orderkey
    AND k.l_orderkey >= o.o_orderkey AND k.l_orderkey <= o.o_orderkey
  JOIN supplier s ON s.s_suppkey = k.l_suppkey AND s.s_nationkey = c.c_nationkey
  JOIN lineitem li ON li.l_orderkey = k.l_orderkey AND li.l_suppkey = k.l_suppkey
  WHERE c.c_nationkey = ANY (ARRAY(
      SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey
      WHERE cr.r_name='ASIA'
    ))
    AND s.s_nationkey = ANY (ARRAY(
      SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey
      WHERE sr.r_name='ASIA'
    ))
    AND o.o_orderdate >= DATE '1994-01-01'
    AND o.o_orderdate < DATE '1995-01-01'
  GROUP BY c.c_nationkey, li.l_orderkey, li.l_linenumber
 ) hits GROUP BY hits.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name
ORDER BY revenue DESC;

CREATE INDEX idx_2024201568_q5_customer_nation ON customer (c_nationkey, c_custkey);
CREATE INDEX idx_2024201568_q5_order_supplier ON lineitem (l_orderkey, l_suppkey);
CREATE INDEX idx_2024201568_q5_orders_1994 ON orders (o_orderkey) INCLUDE (o_custkey) WHERE ((o_orderdate >= '1994-01-01'::date) AND (o_orderdate < '1995-01-01'::date));
```

```ini
default_statistics_target = 100
effective_cache_size = 3GB
jit = off
maintenance_work_mem = 256MB
max_parallel_workers_per_gather = 1
max_parallel_workers = 1
random_page_cost = 0.5
shared_buffers = 16MB
work_mem = 64MB
enable_parallel_hash = on
```

### Q17

[查询](final_sprint/q17/baseline.sql) · [参数](final_sprint/q17/baseline.conf) · [官方回执](final_sprint/q17/baseline_receipt.json)

```sql
SELECT SUM(v.revenue)/7.0 AS avg_yearly
FROM part p
CROSS JOIN LATERAL (
 SELECT SUM(w.l_extendedprice) AS revenue
 FROM (
  SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_quantity
  FROM lineitem l WHERE l.l_partkey=p.p_partkey
 ) w WHERE w.l_quantity < 0.2*w.mean_quantity
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX';

CREATE INDEX idx_2024201568_q17_part_par ON part (p_partkey) INCLUDE (p_name, p_mfgr, p_type, p_comment) WHERE ((p_brand = 'Brand#23'::bpchar) AND (p_container = 'MED BOX'::bpchar));
```

```ini
effective_cache_size = 3GB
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
```

### Q21

[查询](final_sprint/q21/baseline.sql) · [参数](final_sprint/q21/baseline.conf) · [官方回执](final_sprint/q21/baseline_receipt.json)

```sql
SELECT s.s_name,SUM(c.numwait)::bigint AS numwait
FROM (
 SELECT l1.l_suppkey,COUNT(*) AS numwait
 FROM supplier sk
 JOIN nation n ON n.n_nationkey=sk.s_nationkey
 JOIN lineitem l1 ON l1.l_suppkey=sk.s_suppkey
 JOIN orders o ON o.o_orderkey=l1.l_orderkey
 WHERE n.n_name='SAUDI ARABIA' AND o.o_orderstatus='F'
 AND l1.l_receiptdate>l1.l_commitdate
 AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=l1.l_orderkey AND l2.l_suppkey<>l1.l_suppkey)
 AND NOT EXISTS(SELECT 1 FROM lineitem l3 WHERE l3.l_orderkey=l1.l_orderkey AND l3.l_suppkey<>l1.l_suppkey AND l3.l_receiptdate>l3.l_commitdate)
 GROUP BY l1.l_suppkey
) c JOIN supplier s ON s.s_suppkey=c.l_suppkey
GROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;

CREATE INDEX idx_2024201568_q21_late_order ON lineitem (l_orderkey, l_suppkey) WHERE (l_receiptdate > l_commitdate);
CREATE INDEX idx_2024201568_q21_late_supplier ON lineitem (l_suppkey, l_orderkey) WHERE (l_receiptdate > l_commitdate);
CREATE INDEX idx_2024201568_q21_finished ON orders (o_orderkey) WHERE (o_orderstatus = 'F'::bpchar);
```

```ini
shared_buffers = 32MB
work_mem = 64MB
maintenance_work_mem = 512MB
effective_cache_size = 3GB
max_parallel_workers = 2
max_parallel_workers_per_gather = 1
random_page_cost = 0.5
jit = off
default_statistics_target = 100
```

### Q9

[查询](gemini_tests/q9/integer_year.sql) · [参数](gemini_tests/q9/cache1g.conf) · [官方回执](gemini_tests/q9/official_result_1_raw.json)

```sql
SELECT n.n_name AS nation,y.o_year::numeric AS o_year,SUM(y.sum_profit) AS sum_profit
FROM (
 SELECT s.s_nationkey,date_part('year',o.o_orderdate)::int4 AS o_year,
 SUM(l.l_extendedprice*(1-l.l_discount)-ps.ps_supplycost*l.l_quantity) AS sum_profit
 FROM part p
 JOIN partsupp ps ON ps.ps_partkey=p.p_partkey
 JOIN lineitem l ON l.l_partkey=ps.ps_partkey AND l.l_suppkey=ps.ps_suppkey
 JOIN orders o ON o.o_orderkey=l.l_orderkey
 JOIN supplier s ON s.s_suppkey=l.l_suppkey
 WHERE p.p_name LIKE '%green%'
 GROUP BY s.s_nationkey,date_part('year',o.o_orderdate)::int4
) y JOIN nation n ON n.n_nationkey=y.s_nationkey
GROUP BY n.n_name,y.o_year ORDER BY nation,o_year DESC;

CREATE INDEX idx_2024201568_q9_line_cover ON lineitem (l_partkey, l_suppkey) INCLUDE (l_orderkey, l_extendedprice, l_discount, l_quantity);
CREATE INDEX idx_2024201568_q9_orders_cover ON orders (o_orderkey) INCLUDE (o_orderdate);
CREATE INDEX idx_2024201568_q9_green ON part (p_partkey) WHERE ((p_name)::text ~~ '%green%'::text);
CREATE INDEX idx_2024201568_q9_ps_cover ON partsupp (ps_partkey, ps_suppkey) INCLUDE (ps_supplycost);
```

```ini
shared_buffers = 1GB
work_mem = 64MB
maintenance_work_mem = 512MB
effective_cache_size = 3GB
max_parallel_workers = 2
max_parallel_workers_per_gather = 1
random_page_cost = 0.5
jit = off
default_statistics_target = 100
```
