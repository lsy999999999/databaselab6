
- 2026-12-14 15:38:44 本机实际学生索引已准备：

- 2026-12-14 15:38:51 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-14 15:40:08 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_order_supplier,idx_2024201568_q5_orders_1994

- 2026-12-14 15:40:28 第1轮等待提交间隔42s

- 2026-12-14 15:41:10 第1轮已接受：judge_k1YID9Cj2a8Bg35J

- 2026-12-14 15:41:10 第1轮：('queued', '已排队')

- 2026-12-14 15:41:20 第1轮：('running', '构建学生索引')

- 2026-12-14 15:43:02 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-14 15:43:12 第1轮：('running', '热启动测速 (4/5)')

- 2026-12-14 15:43:22 第1轮：('succeeded', '已完成')

- 2026-12-14 15:43:22 第1轮结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class2）：5 次热启动中位数 1.475s，候选得分 92.18。 未超过历史最佳 92.67。", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q5", "query_score": 92.18, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.51952563, "baseline_seconds": 73.403864, "effective_seconds": 1.99454763, "effective_speedup": 36.80226177401439, "index_build_seconds": 103.905126, "measured_runs_ms": [1507.557, 1475.022, 1455.872, 1486.998, 1460.18], "raw_speedup": 49.76458927392269, "setup_amortization_runs": 200, "setup_seconds": 103.905126, "speedup": 49.76458927392269, "statistics_build_seconds": 0.0, "tuned_seconds": 1.475022, "warmup_ms": 11949.74}}

- 2026-12-14 15:43:45 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-14 15:43:46 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_order_supplier,idx_2024201568_q5_orders_1994
