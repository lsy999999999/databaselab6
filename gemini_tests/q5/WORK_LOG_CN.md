# Q5 Gemini建议实测

原最高分和完整冻结历史保留。新候选只经合规接口提交，云端正确性/5次中位数/建设摊销是判断依据。

- 2026-12-10 16:46:36 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "32MB", "work_mem": "64MB"}

- 2026-12-10 16:49:24 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_orders_1994,idx_2024201568_q5_supp_order

- 2026-12-10 16:50:03 第1轮等待提交间隔86s

- 2026-12-10 16:51:08 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "768MB", "work_mem": "64MB"}

- 2026-12-10 16:51:30 第1轮已接受：judge_G9ZZzIlny40NmCLL

- 2026-12-10 16:51:30 第1轮：('queued', '已排队')

- 2026-12-10 16:51:40 第1轮：('running', '构建学生索引')

- 2026-12-10 16:51:43 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_orders_1994,idx_2024201568_q5_supp_cover

- 2026-12-10 16:54:17 恢复核对第1轮任务：judge_G9ZZzIlny40NmCLL

- 2026-12-10 16:54:17 恢复轮询：('succeeded', '已完成')

- 2026-12-10 16:54:17 结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class3）：5 次热启动中位数 4.245s，候选得分 60.86。 未超过历史最佳 92.67。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q5", "query_score": 60.86, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.523851435, "baseline_seconds": 73.403864, "effective_seconds": 4.768372435, "effective_speedup": 15.393903265863502, "index_build_seconds": 104.770287, "measured_runs_ms": [4689.357, 4278.566, 4244.521, 4190.963, 4222.532], "raw_speedup": 17.293792161706822, "setup_amortization_runs": 200, "setup_seconds": 104.770287, "speedup": 17.293792161706822, "statistics_build_seconds": 0.0, "tuned_seconds": 4.244521, "warmup_ms": 19658.873}}

- 2026-12-10 16:54:24 已固定第2轮真实目录/SQL/参数签名清单，等待上一任务结束及提交冷却；尚未声称已接受。

- 2026-12-10 16:55:10 恢复核对第2轮任务：judge_SFKHfYckfFD2Qn3g

- 2026-12-10 16:55:10 恢复轮询：('queued', '已排队')

- 2026-12-10 16:55:20 恢复轮询：('running', '构建学生索引')

- 2026-12-10 16:55:24 B2连接器诊断1：{"depth": 0, "Node Type": "Sort", "Actual Rows": 5, "Actual Loops": 1, "Shared Read Blocks": 86071, "Shared Hit Blocks": 764016, "Temp Read Blocks": 0, "Temp Written Blocks": 0}

- 2026-12-10 16:55:28 B2连接器诊断2：{"depth": 0, "Node Type": "Sort", "Actual Rows": 5, "Actual Loops": 1, "Shared Read Blocks": 1, "Shared Hit Blocks": 850085, "Temp Read Blocks": 0, "Temp Written Blocks": 0}

- 2026-12-10 16:57:33 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 16:57:43 恢复轮询：('running', '热启动测速 (2/5)')

- 2026-12-10 16:57:53 恢复轮询：('running', '热启动测速 (5/5)')

- 2026-12-10 16:58:03 恢复轮询：('succeeded', '已完成')

- 2026-12-10 16:58:03 结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class3）：5 次热启动中位数 3.819s，候选得分 62.80。 未超过历史最佳 92.67。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q5", "query_score": 62.8, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.682579315, "baseline_seconds": 73.403864, "effective_seconds": 4.501121315, "effective_speedup": 16.30790615560203, "index_build_seconds": 136.515863, "measured_runs_ms": [3806.589, 3825.658, 3833.194, 3767.295, 3818.542], "raw_speedup": 19.223008153373723, "setup_amortization_runs": 200, "setup_seconds": 136.515863, "speedup": 19.223008153373723, "statistics_build_seconds": 0.0, "tuned_seconds": 3.818542, "warmup_ms": 9194.751}}
