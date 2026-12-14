
- 2026-12-14 15:29:47 本机实际学生索引已准备：

- 2026-12-14 15:30:34 本机实际学生索引已准备：

- 2026-12-14 15:30:39 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "32MB", "work_mem": "64MB"}

- 2026-12-14 15:31:39 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_finished,idx_2024201568_q21_late_order

- 2026-12-14 15:32:06 第1轮已接受：judge_qEGjlfX7Ug3imLwK

- 2026-12-14 15:32:06 第1轮：('queued', '已排队')

- 2026-12-14 15:32:16 第1轮：('running', '构建学生索引')

- 2026-12-14 15:34:48 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-14 15:35:08 第1轮：('running', '热启动测速 (2/5)')

- 2026-12-14 15:35:18 第1轮：('running', '热启动测速 (5/5)')

- 2026-12-14 15:35:29 第1轮：('succeeded', '已完成')

- 2026-12-14 15:35:29 第1轮结果：{"best_updated": false, "historical_best_score": 98.22, "message": "TPCH_Q21 官方评测完成（节点 judge-class1）：5 次热启动中位数 3.020s，候选得分 95.60。 未超过历史最佳 98.22。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q21", "query_score": 95.6, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.8013871450000001, "baseline_seconds": 153.683658, "effective_seconds": 3.821646145, "effective_speedup": 40.2139947470202, "index_build_seconds": 160.277429, "measured_runs_ms": [3640.529, 2962.486, 2935.949, 3023.781, 3020.259], "raw_speedup": 50.88426456141676, "setup_amortization_runs": 200, "setup_seconds": 160.277429, "speedup": 50.88426456141676, "statistics_build_seconds": 0.0, "tuned_seconds": 3.020259, "warmup_ms": 16691.792}}
