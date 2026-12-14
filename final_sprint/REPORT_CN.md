# final_sprint 实验报告

2026-12-11T13:38:48.608632+08:00

起点Q17=93.79、Q21=98.22、Q5=92.67、Q9=100.00，总384.68。Q9无新增提交。

|题目|轮次与方案|状态/节点|热秒|建设秒|有效秒|官方分数|
|---|---|---|---:|---:|---:|---:|
|q21|1 sprint_q21_include16|judge-class3|2.776425|161.140236|3.582126180|98.12|
|q5|1 sprint_q5_cover_group_live|judge-class1|1.493921|134.670022|2.167271110|89.01|

## 计划检查与未提交候选

|题目|候选|允许提交|计划结论|
|---|---|---|---|
|q17|range4_window|False|EXPLAIN生成串行Append，Parallel Aware=false，无Gather/Parallel Append。分支估计465至475零件，enable_parallel_append=on。|
|q17|range4_lateral|False|等价逐零件LATERAL也生成串行Append，无Gather/Parallel Append。|
|q17|range8_window|False|仅准备并核对语义。四分支未通过计划条件，未满足追加八分支的触发条件。|
|q17|range8_lateral|False|仅准备并核对语义。四分支未通过计划条件。|
|q21|key_counts|True|两张新INCLUDE索引均走Index Only Scan，完成订单仍先筛选，主Hash Join与反连接位于Gather下。l2半连接与最终聚合仍在Gather上方，零并行代价未改变该边界。选择此版正式测建设摊销和16MB组合。|
|q21|saop_ordered|False|仅沙特数组InitPlan并行，主迟到索引/反连接/半连接/订单探测均串行，估算1977行。订单F检查仍在最后，结构弱于key_counts，未选作2A正式候选。|
|q21|group_range2|False|外层Append串行，分支内为Partial/Finalize HashAggregate及Gather，不是Parallel Append内部无Sort的流式GroupAggregate。|
|q21|group_range4|False|外层Append串行，分支内为Partial/Finalize HashAggregate及Gather，不是Parallel Append内部无Sort的流式GroupAggregate。|
|q21|group_range2_ordered|False|增加有序输出仍为串行Append，保留HashAggregate并额外Sort，没有形成无Sort的流式GroupAggregate。|
|q21|group_range4_ordered|False|增加有序输出仍为串行Append，保留HashAggregate并额外Sort，没有形成无Sort的流式GroupAggregate。|
|q21|group_range2_outer_saudi|False|沙特过滤移到外层关联的替代计划仍串行Append，分支为HashAggregate+Gather，未满足计划条件。只保存估算。|
|q5|cover_direct|True|用户明确取消HashAggregate前提，允许提交当前Index Only Scan及Gather内Partial GroupAggregate版本，以官方成绩判断。|
|q5|cover_country_plus0|False|与cover_direct计划结构相同，仅保存估算备选，未选择额外提交。HashAggregate前提已由用户取消。|
|q5|cover_country_bigint|False|与cover_direct计划结构相同，仅保存估算备选，未选择额外提交。HashAggregate前提已由用户取消。|

## 当前保留最高

|题目|本轮前|当前最高|
|---|---:|---:|
|q17|93.79|93.79|
|q21|98.22|98.22|
|q5|92.67|92.67|
|q9|100.00|100.00|

历史最高总分 **384.68/400**。

- Q17最佳复现 [SQL](q17/baseline.sql) · [参数](q17/baseline.conf) · [目录](q17/baseline_catalog.json) · [清单](q17/baseline_manifest.yaml) · [回执](q17/baseline_receipt.json)

- Q21最佳复现 [SQL](q21/baseline.sql) · [参数](q21/baseline.conf) · [目录](q21/baseline_catalog.json) · [清单](q21/baseline_manifest.yaml) · [回执](q21/baseline_receipt.json)

- Q5最佳复现 [SQL](q5/baseline.sql) · [参数](q5/baseline.conf) · [目录](q5/baseline_catalog.json) · [清单](q5/baseline_manifest.yaml) · [回执](q5/baseline_receipt.json)

## 本轮与旧实验的关系

Q17四区间为新组合，旧四分支是mod取模。新计划每分支估计465至475个零件，估算已改善，但窗口和LATERAL两个四区间版本均为串行Append。enable_parallel_append确认on，parallel_setup_cost/parallel_tuple_cost均0。用户要求Gather→Parallel Append未满足，因此没有正式提交。8分支只准备并通过语义核对，追加触发条件未成立。

Q21原最高使用两张双键迟到局部索引。本轮单键INCLUDE重新建两张索引，不能把Q5旧单键INCLUDE测试当作Q21已测结果。Q5早期已测试订单前导宽索引，但本轮16MB/JIT off/双数组/去自连接及主键去重的组合属于新底座复测。上一轮供应商前导覆盖版62.80不能代表本轮订单前导方案。

## 正确性与计划约束

Q17的4/8分支窗口和LATERAL共24项独立边界通过。Q21四种SQL覆盖重复迟到行/同名供应商、空集合、未完成订单、区间边界、NULL供应商等；Q5直接聚合覆盖重复明细、同名国家、日期、NaN、空、NULL金额和折扣。全部结果以各题semantic_checks.json为准。正式提交仍由官方做全量参考比对。

每次切题均只移除本人学生索引，shared_buffers变化后真实重启，再用SHOW核对。没有添加已拒绝参数、fillfactor或显式索引方法。来自目录的简单谓词以课程接受的等价简写恢复。成绩按官方热中位数与建设/200，跨节点及多项组合变化不作单因素因果结论。

## Q21 2A计划与索引

新INCLUDE迟到订单索引为813MB、供应商索引814MB，对照原双键均813MB；实际总索引体积没有出现预期的明显缩小。完整定义和实时目录在sprint_q21_include_indexes_catalog.json。

key_counts保持完成订单先过滤，主Hash Join与反连接在Gather下，两张迟到索引均Index Only Scan。l2半连接与最终聚合仍位于Gather上方，parallel_setup_cost/parallel_tuple_cost设0未将它们移入worker。2A的要求是检查该变化并测索引/缓存组合，因此保留该结构作为2A正式候选，未将其记为实现Partial Aggregate。

有序SAOP版只对沙特数组InitPlan启用并行，主迟到扫描/反连接/半连接/订单探测全部串行，l1估为1977行且F条件检查在后。选择主流程并行且先筛F的key_counts进入正式评测，SAOP未提交。

Q21 2A正式98.12（class3），正确性通过。热2.776425s、建设161.140236s、有效3.582126180s。原98.22为class1，热2.774113s、建设159.771207s、有效3.572969035s。此次单键INCLUDE+16MB+零并行代价没有胜过原版，建设时间也未减少；不同节点不据此估计单独INCLUDE成本。已满足继续2B的未满分条件。

## Q21 2B计划门槛

按条件删除late_supplier后，2/4区间均采用late_order的Index Only Scan，但各分支内部为Partial/Finalize HashAggregate和Gather，外层Append的Parallel Aware=false。不是指定的Parallel Append内无Sort流式GroupAggregate。增加ORDER BY l_orderkey仍保留哈希聚合并增加Sort，外层仍串行；将沙特筛选改为外层supplier/nation关联的替代写法也未改变该限制。均记录估算计划，未提交2B，未通过本地时延排名挑选计划。

## Q5原提交条件（用户已取消）

宽订单覆盖索引已实际建立，16MB已重启并SHOW核对，直接SUM去除自连接和MAX主键去重，明细使用Index Only Scan。部分聚合确实位于Gather Merge内，但Strategy=Sorted，为Partial GroupAggregate。enable_hashagg确认on，未使用enable_sort等禁用参数。国家编号+0或转bigint两种内部表达式的估算计划仍为Sorted。此前按用户指定HashAggregate门槛暂停正式提交并询问，随后用户明确取消这一条件，正式结果见文末。

cover_review_manifest.yaml由当前实时目录生成且服务器validate通过，供审阅。此草稿不等于官方已接受任务；若用户坚持Hash条件则恢复原最佳，若允许当前部分排序聚合则提交一次。

## 用户答复前的检查点

本轮目前只有Q21 2A一次正式评测，已完成且正确，98.12未胜98.22。Q17和Q21 2B均未通过用户要求的计划条件，Q5等待是否放宽Partial HashAggregate这一项要求的明确选择。Q5宽索引2319MB，对照旧窄索引1285MB；已校验的候选清单和目录保留。

本机已恢复历史最佳Q5=92.67，索引与22项参数逐值匹配最佳目录，签名草稿有效。Q9原任务ID只读核对未变，无新增Q9评测。检查点见CHECKPOINT_CHECKS.json。本轮尚未标记全部完成，Q5正式提交仍待用户选择。

## 用户取消HashAggregate前提后的继续执行

用户明确回复“取消这个前提”“可以，冲分既可以”，该决定保存在q5/PLAN_DECISION.json。当前并行GroupAggregate版本已获正式测试授权。HashAggregate此前被当作减少排序的性能假设，本轮改为按整体官方耗时判断。

复用先前已保存清单再次validate通过，但submit-query拒绝，因为本机恢复最佳后平台草稿已同步成另一状态。旧清单的校验有效不足以保证正式接受。已保留saved_manifest_submission_rejection.json及原准备文件，执行resync_q5.py重建覆盖候选，再从实时catalog生成最新签名提交。此次拒绝没有创建评分任务，不计入正式评测轮数。

## Q5正式结果

用户取消HashAggregate前提后，已实际提交并行Partial GroupAggregate版本。任务judge_J11NcBl5nQhtHgJj，judge-class1，正确性通过，得89.01，未超过92.67。5次热运行[1520.528,1493.921,1492.310,1494.821,1482.026]毫秒，中位1.493921秒；索引建设134.670022秒，统计0，建设摊销0.673350110秒，有效2.167271110秒。

原92.67在class2，热1.451344秒、建设103.594491秒、有效1.969316455秒。此次观察到热时延多42.577毫秒，建设多31.075531秒，合计有效耗时多197.954655毫秒。跨节点差异保留，不把全部热分差归因于索引宽度；当前候选的官方整体成绩没有胜过最佳。

本轮因此完成两次官方评测，Q21 2A=98.12、Q5覆盖直接聚合=89.01，全部正确且终结，均未更新历史最高。Q17与Q21 2B保留未满足原计划门槛的EXPLAIN，未正式提交。最终保留Q17=93.79、Q21=98.22、Q5=92.67、Q9=100.00，总384.68。Q9无新提交。


最终核验见[FINAL_CHECKS.json](FINAL_CHECKS.json)。
