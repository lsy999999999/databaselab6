# Q21 后续控制变量实验

用户授权执行晚查订单状态与窄索引并行对照。原最高分保留，性能以云端官方为准。

- 2026-12-10 17:21:40 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "32MB", "work_mem": "64MB"}

- 2026-12-10 17:23:01 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_finished,idx_2024201568_q21_late_order

- 2026-12-11 00:55:46 第1轮已接受：judge_K5rHhyOs-LsU4MMN

- 2026-12-11 00:55:47 第1轮：('running', '评测机已领单')

- 2026-12-11 00:55:57 第1轮：('running', '构建学生索引')

- 2026-12-11 00:56:37 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "32MB", "work_mem": "64MB"}

- 2026-12-11 00:56:38 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_late_order

- 2026-12-11 00:56:40 已固定第2轮真实目录/SQL/参数签名清单，等待上一任务结束及提交冷却；尚未声称已接受。

- 2026-12-11 00:58:29 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-11 00:59:09 第1轮：('running', '热启动测速 (2/5)')

- 2026-12-11 00:59:19 第1轮：('running', '热启动测速 (4/5)')

- 2026-12-11 00:59:29 第1轮：('succeeded', '已完成')

- 2026-12-11 00:59:29 第1轮结果：{"best_updated": false, "historical_best_score": 98.22, "message": "TPCH_Q21 官方评测完成（节点 judge-class1）：5 次热启动中位数 4.196s，候选得分 85.37。 未超过历史最佳 98.22。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q21", "query_score": 85.37, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.80301986, "baseline_seconds": 153.683658, "effective_seconds": 4.99887786, "effective_speedup": 30.74363133169251, "index_build_seconds": 160.603972, "measured_runs_ms": [4235.327, 4194.238, 4195.858, 4188.834, 4207.076], "raw_speedup": 36.627468803758376, "setup_amortization_runs": 200, "setup_seconds": 160.603972, "speedup": 36.627468803758376, "statistics_build_seconds": 0.0, "tuned_seconds": 4.195858, "warmup_ms": 35684.362}}

- 2026-12-11 00:59:33 恢复提交等待间隔172.0

- 2026-12-11 01:02:25 恢复核对第2轮任务：judge_XvEOZJ4wPUG99I4-

- 2026-12-11 01:02:25 恢复轮询：('queued', '已排队')

- 2026-12-11 01:02:36 恢复轮询：('running', '构建学生索引')

- 2026-12-11 01:04:59 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-11 01:05:59 恢复轮询：('running', '热启动测速 (2/5)')

- 2026-12-11 01:06:10 恢复轮询：('running', '热启动测速 (4/5)')

- 2026-12-11 01:06:20 恢复轮询：('succeeded', '已完成')

- 2026-12-11 01:06:20 结果：{"best_updated": false, "historical_best_score": 98.22, "message": "TPCH_Q21 官方评测完成（节点 judge-class3）：5 次热启动中位数 4.185s，候选得分 85.96。 未超过历史最佳 98.22。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q21", "query_score": 85.96, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.735010705, "baseline_seconds": 153.683658, "effective_seconds": 4.919964705, "effective_speedup": 31.23673993917402, "index_build_seconds": 147.002141, "measured_runs_ms": [4541.851, 4190.118, 4166.204, 4165.785, 4184.954], "raw_speedup": 36.7229025695384, "setup_amortization_runs": 200, "setup_seconds": 147.002141, "speedup": 36.7229025695384, "statistics_build_seconds": 0.0, "tuned_seconds": 4.184954, "warmup_ms": 60339.068}}
