# Q17 后续控制变量实验

用户授权执行晚查订单状态与窄索引并行对照。原最高分保留，性能以云端官方为准。

- 2026-12-11 00:59:18 实际参数已核对：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "min_parallel_index_scan_size": "8kB", "min_parallel_table_scan_size": "8MB", "parallel_setup_cost": "0", "parallel_tuple_cost": "0", "random_page_cost": "1.1", "shared_buffers": "768MB", "work_mem": "32MB"}

- 2026-12-11 00:59:22 本机实际学生索引已准备：idx_2024201568_q17_part_filter

- 2026-12-11 00:59:23 已固定第1轮真实目录/SQL/参数签名清单，等待上一任务结束及提交冷却；尚未声称已接受。

- 2026-12-11 00:59:23 恢复核对第1轮任务：judge_IX1HUsnQ2UYEG1xC

- 2026-12-11 00:59:23 恢复轮询：('queued', '已排队')

- 2026-12-11 00:59:34 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-11 00:59:44 恢复轮询：('succeeded', '已完成')

- 2026-12-11 00:59:44 结果：{"best_updated": false, "historical_best_score": 93.79, "message": "TPCH_Q17 官方评测完成（节点 judge-class1）：5 次热启动中位数 0.084s，候选得分 91.73。 未超过历史最佳 93.79。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q17", "query_score": 91.73, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.004334835, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.088328835, "effective_speedup": 574.4966521974394, "index_build_seconds": 0.866967, "measured_runs_ms": [90.494, 84.958, 83.994, 82.025, 80.939], "raw_speedup": 604.1457723170703, "setup_amortization_runs": 200, "setup_seconds": 0.866967, "speedup": 604.1457723170703, "statistics_build_seconds": 0.0, "tuned_seconds": 0.083994, "warmup_ms": 12608.993}}

- 2026-12-11 01:00:35 实际参数已核对：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "min_parallel_index_scan_size": "8kB", "min_parallel_table_scan_size": "8MB", "parallel_setup_cost": "0", "parallel_tuple_cost": "0", "random_page_cost": "1.1", "shared_buffers": "768MB", "work_mem": "32MB"}

- 2026-12-11 01:00:36 本机实际学生索引已准备：idx_2024201568_q17_part_filter

- 2026-12-11 01:00:37 已固定第2轮真实目录/SQL/参数签名清单，等待上一任务结束及提交冷却；尚未声称已接受。

- 2026-12-11 01:00:38 恢复提交等待间隔107.0

- 2026-12-11 01:02:25 恢复提交等待间隔181.0

- 2026-12-11 01:05:27 恢复核对第2轮任务：judge_rj-ojaUoVXPKT-x2

- 2026-12-11 01:05:27 恢复轮询：('queued', '已排队')

- 2026-12-11 01:05:37 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-11 01:05:47 恢复轮询：('succeeded', '已完成')

- 2026-12-11 01:05:47 结果：{"best_updated": false, "historical_best_score": 93.79, "message": "TPCH_Q17 官方评测完成（节点 judge-class1）：5 次热启动中位数 0.080s，候选得分 92.62。 未超过历史最佳 93.79。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q17", "query_score": 92.62, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.004322745, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.084794745, "effective_speedup": 598.4406227060415, "index_build_seconds": 0.864549, "measured_runs_ms": [91.304, 85.166, 80.472, 77.554, 78.113], "raw_speedup": 630.5872850183915, "setup_amortization_runs": 200, "setup_seconds": 0.864549, "speedup": 630.5872850183915, "statistics_build_seconds": 0.0, "tuned_seconds": 0.080472, "warmup_ms": 13024.148}}
