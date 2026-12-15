# 2026-12-15 Q17 实测与 Q21 切换

[上轮回执](switch_20261215_033115/q17/previous_task.json) 使用 Q17 暂存明细查询和 768MB 串行参数，但带了 Q5 的三个学生索引。class2，热中位 224.080 ms，建索引 103.630521 s，有效 742.233 ms，49.74 分。

[本轮回执](switch_20261215_033115/q17/official_result_1_raw.json) 只保留 idx_2024201568_q17_part_par 作为学生索引。class1，热中位 77.705 ms，建索引 0.870204 s，有效 82.056 ms，93.33 分，正确。节点不同，热耗时差距不能全部归因于索引。历史最高 93.79 仍保留。已核对实时目录、重启后的 SHOW、计划、边界、全量结果和签名清单。退出后保留 Q17 环境。

## 切到 Q21 时

开启 Docker 和本地课程连接器。运行以下命令切换本机学生索引和参数，脚本不提交成绩。

```bash
python3 -B /Applications/数据库概论/lab6/final_sprint/switch_1215/switch.py q21
```

这里使用 16MB 双键试验配置。运行完成后刷新工作台，选 Q21，② 用 [Q21 SQL](../../gemini_tests/q21/baseline.sql)。③ 核对下表三个学生索引，无需再次创建。⑥ 点击同步本地状态到提交草稿，核对没有其他题的学生索引，校验合规性后再提交。切回 Q17 用同一命令将 q21 改为 q17。

如不使用脚本，在③「创建或重置我的索引」中先重置本人旧索引，再按下表逐条创建。索引名包含前缀 idx_2024201568_，如已预填不用重复输入。INCLUDE 全留空。④ 使用 [Q21 参数](../manual_1215/q21_dual16.conf)，修改共享缓冲区后重启课程容器并 SHOW shared_buffers 核对。

|名称后缀|表|按顺序选择列|WHERE 条件|
|---|---|---|---|
|q21_late_supplier|lineitem|l_suppkey, l_orderkey|l_receiptdate > l_commitdate|
|q21_finished|orders|o_orderkey|o_orderstatus = 'F'|
|q21_late_order|lineitem|l_orderkey, l_suppkey|l_receiptdate > l_commitdate|

本轮仅执行了脚本的 Q17 分支，未更改 Q21 成绩。
