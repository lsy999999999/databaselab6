# Q5 第七轮：减少排序去重与最终参数组合

保留第19轮92.67，16MiB。先看等价SQL的计划，再顺序测量、精确验证和按规则正式提交。

- 13:06:42 会话恢复；无未结束官方任务。

- 13:06:50 第22轮已接受：judge_T9R0A5EsKaI6NN3Q

- 13:06:51 第22轮：('queued', '已排队')

- 13:07:06 第22轮：('running', '构建学生索引')

- 13:08:37 第22轮：('running', '第 1 轮冷启动正确性校验')

- 13:09:07 第22轮：('succeeded', '已完成')

- 13:09:07 第22轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class2）：5 次热启动中位数 1.641s，候选得分 89.05。 未超过历史最佳 92.67。", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q5", "query_score": 89.05, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.52356638, "baseline_seconds": 73.403864, "effective_seconds": 2.16496938, "effective_speedup": 33.90526659550261, "index_build_seconds": 104.713276, "measured_runs_ms": [3999.611, 1638.487, 1631.859, 1642.146, 1641.403], "raw_speedup": 44.72019607616168, "setup_amortization_runs": 200, "setup_seconds": 104.713276, "speedup": 44.72019607616168, "statistics_build_seconds": 0.0, "tuned_seconds": 1.641403, "warmup_ms": 19635.534}}

- 已生成9类预估候选；单边/去掉冗余边界使明细改成大索引全扫，逐订单LATERAL引入重复供应商探查，未运行昂贵计划。原国家数组复用版因ANY重载类型报错，显式integer[]转换后通过；保留错误及修正记录。
- 首轮8组16次计划计时+8次精确金额校验；第二轮7组14次计划计时+7次精确金额校验。已选择提前去重后国家编号聚合、按订单号有序取价格、原SQL工作内存8MiB作为正式候选。
- 5个提前去重SQL × 3类只读边界数据（重复供应商/同名国家/日期边界/折扣超范围、NaN金额、空合格集）共15项与原题双向EXCEPT ALL等价通过，且真实五国Decimal一致。
- 本地强波动：同一候选1.076s→5.505s，不能以最优单次预测分数；官方结果为准。

- 13:09:35 会话恢复；无未结束官方任务。

- 13:11:52 第23轮已接受：judge_ttHGgwsKqlO0XbgG

- 13:11:53 第23轮：('queued', '已排队')

- 页访问证据已保存plan_comparison.json：原价格节点PG读65777块，提前去重约134974块，订单有序取价格约121662块。阶段拆开后索引页即时复用机会变少，虽然字段更窄，PG缓存外累计读量反而增加；这不是物理SSD读取量。

- 13:12:08 第23轮：('running', '构建学生索引')

- 13:13:39 第23轮：('running', '第 1 轮冷启动正确性校验')

- 13:14:09 第23轮：('succeeded', '已完成')

- 13:14:09 第23轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class3）：5 次热启动中位数 1.671s，候选得分 88.63。 未超过历史最佳 92.67。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q5", "query_score": 88.63, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.51811258, "baseline_seconds": 73.403864, "effective_seconds": 2.18892658, "effective_speedup": 33.53418276824981, "index_build_seconds": 103.622516, "measured_runs_ms": [4076.333, 1670.814, 1679.596, 1639.772, 1653.229], "raw_speedup": 43.932995533913406, "setup_amortization_runs": 200, "setup_seconds": 103.622516, "speedup": 43.932995533913406, "statistics_build_seconds": 0.0, "tuned_seconds": 1.670814, "warmup_ms": 20078.708}}

- 13:16:54 第24轮已接受：judge_dqnV4V1TSfc4EMsD

- 13:16:54 第24轮：('queued', '已排队')

- 13:17:09 第24轮：('running', '构建学生索引')

- 13:18:40 第24轮：('running', '第 1 轮冷启动正确性校验')

- 13:19:10 第24轮：('running', '热启动测速 (5/5)')

- 13:19:25 第24轮：('succeeded', '已完成')

- 13:19:25 第24轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class2）：5 次热启动中位数 1.580s，候选得分 90.16。 未超过历史最佳 92.67。", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q5", "query_score": 90.16, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.52248456, "baseline_seconds": 73.403864, "effective_seconds": 2.10284956, "effective_speedup": 34.906854677706946, "index_build_seconds": 104.496912, "measured_runs_ms": [2925.365, 1578.335, 1567.807, 1580.365, 1597.667], "raw_speedup": 46.44741183207677, "setup_amortization_runs": 200, "setup_seconds": 104.496912, "speedup": 46.44741183207677, "statistics_build_seconds": 0.0, "tuned_seconds": 1.580365, "warmup_ms": 22062.688}}

- 正式第22轮89.05、第23轮88.63、第24轮90.16，均正确但未胜92.67；第25轮8MiB工作内存待提交。
- 追加当前小缓存底座上的行号覆盖索引复测（早期同类方法为1GiB/旧SQL，不能称全新方向）：用INCLUDE保存行号，命中后按主键即时取价格，消除末端去重并保留并行。会计入较大索引建设摊销。新增3项边界检验通过，累计独立边界案例18项。

- 13:21:56 第25轮已接受：judge_Ph70-K9voHbNHE-o

- 13:21:56 第25轮：('queued', '已排队')

- 13:22:11 第25轮：('running', '构建学生索引')

- 13:23:57 第25轮：('running', '热启动测速 (2/5)')

- 13:24:12 第25轮：('succeeded', '已完成')

- 13:24:12 第25轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class1）：5 次热启动中位数 1.612s，候选得分 89.51。 未超过历史最佳 92.67。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q5", "query_score": 89.51, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.52652817, "baseline_seconds": 73.403864, "effective_seconds": 2.13892817, "effective_speedup": 34.318059404491365, "index_build_seconds": 105.305634, "measured_runs_ms": [1900.22, 1603.182, 1610.501, 1612.97, 1612.4], "raw_speedup": 45.524599354998756, "setup_amortization_runs": 200, "setup_seconds": 105.305634, "speedup": 45.524599354998756, "statistics_build_seconds": 0.0, "tuned_seconds": 1.6124, "warmup_ms": 11693.606}}

- 13:24:12 本轮4个官方候选均已完成，等待最终恢复及报告。

- 13:25:09 重新验证行号覆盖索引：保留最新小缓存/动态筛选，仅替换自建明细索引，使价格按明细主键即时精确读取，消除末端主键去重。该路线早期试过，本次是新底座复测，非全新方法。

- 13:26:57 第26轮已接受：judge_I1VTU5AtfG2c2vdM

- 13:26:57 第26轮：('queued', '已排队')

- 13:27:12 第26轮：('running', '构建学生索引')

- 13:28:58 第26轮：('running', '第 1 轮冷启动正确性校验')

- 13:29:13 第26轮：('running', '热启动测速 (2/5)')

- 13:29:29 第26轮：('succeeded', '已完成')

- 13:29:29 第26轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class1）：5 次热启动中位数 1.647s，候选得分 87.64。 未超过历史最佳 92.67。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q5", "query_score": 87.64, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.599760575, "baseline_seconds": 73.403864, "effective_seconds": 2.247049575, "effective_speedup": 32.66677549826643, "index_build_seconds": 119.952115, "measured_runs_ms": [1963.756, 1650.678, 1622.302, 1647.289, 1630.911], "raw_speedup": 44.56040439777112, "setup_amortization_runs": 200, "setup_seconds": 119.952115, "speedup": 44.56040439777112, "statistics_build_seconds": 0.0, "tuned_seconds": 1.647289, "warmup_ms": 13188.53}}

- 13:29:29 行号覆盖索引正式复测结束；开始恢复最高分。

- 行号覆盖索引本机建设API43.135s，不替代云端建设计分。保留供应商等式版本地后两次2.486/2.460s，主键版6.053/4.243s，波动及页访问成本仍显著。原方案价格节点读65777块，主键版约121673块；行号覆盖索引读取也增加。
- 新发现：两侧相同lineitem主键已保证供应商相同，移除冗余等式后出现内置PK查找+并行Partial/Finalize Aggregate，实际Gather只传10条国家部分结果。追加第27轮验证整体代价，所有候选结束后统一恢复最高分。

- 13:29:39 主键精确读取版本：移除由相同主键保证的供应商等式，内置PK索引+并行部分聚合。21项边界与真实Decimal通过，追加第27轮。

- 13:31:58 第27轮已接受：judge_jySxeQUxLrUmCKzL

- 13:31:59 第27轮：('queued', '已排队')

- 13:32:14 第27轮：('running', '构建学生索引')

- 13:34:15 第27轮：('running', '第 1 轮冷启动正确性校验')

- 13:34:30 第27轮：('succeeded', '已完成')

- 13:34:30 第27轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class1）：5 次热启动中位数 1.673s，候选得分 87.22。 未超过历史最佳 92.67。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q5", "query_score": 87.22, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.599833755, "baseline_seconds": 73.403864, "effective_seconds": 2.272487755, "effective_speedup": 32.30110430231999, "index_build_seconds": 119.966751, "measured_runs_ms": [1704.653, 1697.885, 1672.654, 1651.471, 1646.977], "raw_speedup": 43.88466712183153, "setup_amortization_runs": 200, "setup_seconds": 119.966751, "speedup": 43.88466712183153, "statistics_build_seconds": 0.0, "tuned_seconds": 1.672654, "warmup_ms": 19735.196}}

- 第27轮87.22，正确但未胜；本轮6次正式均结束。恢复脚本首次把数据库目录的USING btree规范化定义交给只接受课程简写的接口，被语法校验拒绝；未改变索引。已将等价默认B-tree DDL转为接口接受的标准简写，使用新动作名重试恢复；拒绝记录保留。

- 最终最高92.67，90目标达到：True；已同步最佳本机实际参数、最高分索引及平台草稿，精确金额/清单再验证通过，无未完成正式任务。
