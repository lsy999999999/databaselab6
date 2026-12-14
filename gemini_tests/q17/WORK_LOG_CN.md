# Q17 Gemini建议实测

原最高分和完整冻结历史保留。新候选只经合规接口提交，云端正确性/5次中位数/建设摊销是判断依据。

- 2026-12-10 16:27:42 实际参数已核对：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "min_parallel_index_scan_size": "8kB", "min_parallel_table_scan_size": "8MB", "parallel_setup_cost": "0", "parallel_tuple_cost": "0", "random_page_cost": "1.1", "shared_buffers": "768MB", "work_mem": "32MB"}

- 2026-12-10 16:27:46 本机实际学生索引已准备：idx_2024201568_q17_part_par

- 2026-12-10 16:28:42 第1轮已接受：judge_U8YvDznsQqnAdC6N

- 2026-12-10 16:28:42 第1轮：('queued', '已排队')

- 2026-12-10 16:28:52 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 16:29:03 第1轮：('succeeded', '已完成')

- 2026-12-10 16:29:03 第1轮结果：{"best_updated": true, "historical_best_score": 93.79, "message": "TPCH_Q17 官方评测完成（节点 judge-class2）：5 次热启动中位数 0.076s，候选得分 93.79。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q17", "query_score": 93.79, "status": "accepted", "timing": {"amortized_setup_seconds": 0.004303455, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.080346455, "effective_speedup": 631.5726064080861, "index_build_seconds": 0.860691, "measured_runs_ms": [83.728, 78.093, 76.043, 75.555, 75.216], "raw_speedup": 667.3148087266416, "setup_amortization_runs": 200, "setup_seconds": 0.860691, "speedup": 667.3148087266416, "statistics_build_seconds": 0.0, "tuned_seconds": 0.076043, "warmup_ms": 13506.708}}

- 2026-12-10 16:37:35 实际参数已核对：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "min_parallel_index_scan_size": "8kB", "min_parallel_table_scan_size": "8MB", "parallel_setup_cost": "0", "parallel_tuple_cost": "0", "random_page_cost": "1.1", "shared_buffers": "768MB", "work_mem": "32MB"}

- 2026-12-10 16:37:45 本机实际学生索引已准备：idx_2024201568_q17_part_par

- 2026-12-10 16:39:07 第2轮等待提交间隔70s

- 2026-12-10 16:48:28 恢复核对第2轮任务：judge_TEcgmNhY9y2zyYbQ

- 2026-12-10 16:48:29 恢复轮询：('running', '构建学生索引')

- 2026-12-10 16:48:41 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 16:48:56 恢复轮询：('succeeded', '已完成')

- 2026-12-10 16:48:56 结果：{"best_updated": false, "historical_best_score": 93.79, "message": "TPCH_Q17 官方评测完成（节点 judge-class2）：5 次热启动中位数 0.077s，候选得分 93.59。 未超过历史最佳 93.79。", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q17", "query_score": 93.59, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.00432104, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08106204, "effective_speedup": 625.9973225445598, "index_build_seconds": 0.864208, "measured_runs_ms": [83.327, 77.647, 76.741, 76.421, 76.212], "raw_speedup": 661.2452274533822, "setup_amortization_runs": 200, "setup_seconds": 0.864208, "speedup": 661.2452274533822, "statistics_build_seconds": 0.0, "tuned_seconds": 0.076741, "warmup_ms": 14301.743}}
