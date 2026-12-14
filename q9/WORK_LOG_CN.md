# Q9：结合ICS、索引、查询优化与公开资料

用户目标每题93+；正式平台测速为依据。本机只看预估计划、准备实际索引/参数及必要正确性/数据检查，不用波动大的本机时延排名。所有正式候选、规则拒绝及失败原因持续记录。

- 2026-12-10 02:11:25 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 02:12:02 本机实际学生索引已准备：idx_2024201568_q9_green,idx_2024201568_q9_ps_cover,idx_2024201568_q9_orders_cover

- 2026-12-10 02:12:02 Q9首版真实索引准备完成：先不建巨型明细覆盖索引，使用绿色零件、partsupp覆盖及订单日期覆盖索引。

- 2026-12-10 02:12:02 Q21已达93目标并保存最高分，现转入Q9，等待预估计划选择首个正式候选。

- 2026-12-10 02:13:27 预估计划发现不建明细覆盖索引会对约326万绿色零件明细做随机堆访问；early_partsupp还会串行扫约6000万行。决定新增明细覆盖索引，用建设/200换取减少重复随机读取，云端验证。这里只看估算计划，未在本地跑耗时。

- 2026-12-10 02:15:13 本机实际学生索引已准备：idx_2024201568_q9_green,idx_2024201568_q9_ps_cover,idx_2024201568_q9_orders_cover,idx_2024201568_q9_line_cover

- 2026-12-10 02:15:59 覆盖索引后的late_nation计划成为并行绿色零件→partsupp→明细Index Only Scan，接并行订单覆盖索引扫描/Hash Join。early_partsupp物化版本仍为串行主连接且将约326万行估成80行，因此首轮选late_nation，work_mem128MB给共享哈希留余量；采用国家编号先聚合、保留最终同名国家再汇总。

- 2026-12-10 02:16:06 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 02:16:10 第1轮已接受：judge_4zzYuxuOwTTp5tsQ

- 2026-12-10 02:16:10 第1轮：('queued', '已排队')

- 2026-12-10 02:16:20 第1轮：('running', '构建学生索引')

- 2026-12-10 02:17:20 更正首轮记录：参数替换脚本未匹配等号周围空格，work128.conf虽命名128但实际内容及提交前核验均为work_mem64MB。首轮已接受清单也是64MB，保留原文件不改历史；后续真正128MB配置另存cache512_work128.conf/cache128_work128.conf。不得把首轮宣称为128MB实测。

- 2026-12-10 02:17:54 仅做一次平台连接器ANALYZE诊断行数、回表、读页与溢写，不用于本地性能排名。云端第1轮独立进行中。

- 2026-12-10 02:19:05 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 02:19:16 第1轮：('running', '热启动测速 (1/5)')

- 2026-12-10 02:19:26 第1轮：('running', '热启动测速 (2/5)')

- 2026-12-10 02:19:36 第1轮：('running', '热启动测速 (3/5)')

- 2026-12-10 02:19:46 第1轮：('running', '热启动测速 (5/5)')

- 2026-12-10 02:19:56 第1轮：('succeeded', '已完成')

- 2026-12-10 02:19:56 第1轮结果：{"best_updated": true, "historical_best_score": 96.63, "message": "TPCH_Q9 官方评测完成（节点 judge-class3）：5 次热启动中位数 6.983s，候选得分 96.63。 已刷新历史最佳！", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q9", "query_score": 96.63, "status": "accepted", "timing": {"amortized_setup_seconds": 0.8326359750000001, "baseline_seconds": 81.31941499999999, "effective_seconds": 7.815667975, "effective_speedup": 10.404666019605315, "index_build_seconds": 166.527195, "measured_runs_ms": [6992.024, 6983.032, 6983.509, 6888.741, 6909.759], "raw_speedup": 11.645287462523441, "setup_amortization_runs": 200, "setup_seconds": 166.527195, "speedup": 11.645287462523441, "statistics_build_seconds": 0.0, "tuned_seconds": 6.983032, "warmup_ms": 16668.055}}

- 2026-12-10 02:20:31 第1轮96.63已达93目标，停止增加不必要的正式评测。最高配置另存准确命名round1_cache512_work64.conf，和原work128.conf逐字相同，原始接受清单/源文件保留不改。实际ANALYZE证据：3261612条明细、435128次lineitem探测、所有Index Only Scan Heap Fetches=0、共享哈希272448KiB/1批、temp读写0。

- 2026-12-10 02:20:31 额外候选仅检查预估计划，未送正式：part_probes.sql的供应组合仍先驱动明细，不能消除重复探测；array_lines.sql的动态数组使326万行估为337行、串行且触发逐行partsupp/orders/supplier查找。cache512_work128/cache128_work128只准备未提交。既有首版已达标，不把这些候选写成实测成功。

- 2026-12-10 02:20:37 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 02:20:38 本机实际学生索引已准备：idx_2024201568_q9_line_cover,idx_2024201568_q9_orders_cover,idx_2024201568_q9_green,idx_2024201568_q9_ps_cover

- 2026-12-10 02:20:39 最高分版本已保存并同步：{"official_correctness": true, "catalog_matches_best": true, "manifest_valid": true, "best_score": 96.63, "target93_reached": true, "task_id": "judge_4zzYuxuOwTTp5tsQ"}

- 2026-12-10 02:23:55 收尾：最高96.63已恢复本机及平台草稿；实际目录与最高目录完全一致、签名清单有效，唯一正式任务已成功结束。综合入口remaining/RESULTS_CN.md；全部四次新官方的接受清单与保存文本逐字一致。
