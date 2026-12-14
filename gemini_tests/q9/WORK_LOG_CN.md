# Q9 Gemini建议实测

原最高分和完整冻结历史保留。新候选只经合规接口提交，云端正确性/5次中位数/建设摊销是判断依据。

- 2026-12-10 16:24:47 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "1GB", "work_mem": "64MB"}

- 2026-12-10 16:24:48 本机实际学生索引已准备：idx_2024201568_q9_line_cover,idx_2024201568_q9_orders_cover,idx_2024201568_q9_green,idx_2024201568_q9_ps_cover

- 2026-12-10 16:25:24 整数年份5项边界通过：重复明细/同名国家/缺失关联、空、NaN价格、BC年份、NULL日期。适用于TPC-H有限日期域；infinity日期不能直接int转换，未声称适用于任意扩展数据。

- 2026-12-10 16:25:27 第1轮已接受：judge_sk2pgjA1p2GhWGWG

- 2026-12-10 16:25:27 第1轮：('queued', '已排队')

- 2026-12-10 16:25:37 第1轮：('running', '构建学生索引')

- 2026-12-10 16:26:49 1GB连接器诊断1：{"Actual Rows": 175, "Shared Hit Blocks": 4877617, "Shared Read Blocks": 185453, "Temp Read Blocks": 0, "Temp Written Blocks": 0, "source": "local-runner", "not_official_performance_comparison": true}

- 2026-12-10 16:26:58 1GB连接器诊断2：{"Actual Rows": 175, "Shared Hit Blocks": 4896651, "Shared Read Blocks": 166419, "Temp Read Blocks": 0, "Temp Written Blocks": 0, "source": "local-runner", "not_official_performance_comparison": true}

- 2026-12-10 16:28:21 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 16:28:31 第1轮：('running', '热启动测速 (1/5)')

- 2026-12-10 16:28:41 第1轮：('running', '热启动测速 (2/5)')

- 2026-12-10 16:28:52 第1轮：('running', '热启动测速 (4/5)')

- 2026-12-10 16:29:02 第1轮：('running', '热启动测速 (5/5)')

- 2026-12-10 16:29:12 第1轮：('succeeded', '已完成')

- 2026-12-10 16:29:12 第1轮结果：{"best_updated": true, "historical_best_score": 100.0, "message": "TPCH_Q9 官方评测完成（节点 judge-class2）：5 次热启动中位数 6.286s，候选得分 100.00。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q9", "query_score": 100.0, "status": "accepted", "timing": {"amortized_setup_seconds": 0.822684445, "baseline_seconds": 81.31941499999999, "effective_seconds": 7.109133445, "effective_speedup": 11.43872394984984, "index_build_seconds": 164.536889, "measured_runs_ms": [6206.434, 6264.445, 6308.802, 6319.05, 6286.449], "raw_speedup": 12.935667655937397, "setup_amortization_runs": 200, "setup_seconds": 164.536889, "speedup": 12.935667655937397, "statistics_build_seconds": 0.0, "tuned_seconds": 6.286449, "warmup_ms": 17370.891}}

- 2026-12-10 16:59:02 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "1GB", "work_mem": "64MB"}

- 2026-12-10 16:59:44 本机实际学生索引已准备：idx_2024201568_q9_line_cover,idx_2024201568_q9_orders_cover,idx_2024201568_q9_green,idx_2024201568_q9_ps_cover

- 2026-12-10 17:02:31 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "1GB", "work_mem": "64MB"}

- 2026-12-10 17:02:32 本机实际学生索引已准备：idx_2024201568_q9_line_cover,idx_2024201568_q9_orders_cover,idx_2024201568_q9_green,idx_2024201568_q9_ps_cover
