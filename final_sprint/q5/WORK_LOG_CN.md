# Q5 final_sprint

按用户指定顺序检查计划和语义，符合条件后提交云端。

- 2026-12-11 02:41:02 5项独立小数据边界通过。

- 2026-12-11 02:55:58 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-11 02:59:58 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_orders_1994,idx_2024201568_q5_line_cover

- 2026-12-11 03:12:52 本机实际学生索引已准备：

- 2026-12-11 03:12:57 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-11 03:14:52 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_order_supplier,idx_2024201568_q5_orders_1994

- 2026-12-11 13:31:53 用户已取消HashAggregate前提。复用此前真实覆盖索引目录生成的签名清单，重新validate通过并原样提交；该候选使用并行Partial GroupAggregate。

- 2026-12-11 13:32:48 保存清单validate通过但submit-query拒绝，要求与最近同步状态一致。重建覆盖候选并实时同步后提交，保留旧清单和拒绝记录。

- 2026-12-11 13:32:54 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-11 13:33:30 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_orders_1994,idx_2024201568_q5_line_cover

- 2026-12-11 13:33:31 当前覆盖候选已重新EXPLAIN、SHOW及实时catalog签名校验通过，准备原样提交。

- 2026-12-11 13:33:31 恢复核对第1轮任务：judge_J11NcBl5nQhtHgJj

- 2026-12-11 13:33:32 恢复轮询：('queued', '已排队')

- 2026-12-11 13:33:42 恢复轮询：('running', '构建学生索引')

- 2026-12-11 13:35:54 恢复轮询：('running', '第 1 轮冷启动正确性校验')

- 2026-12-11 13:36:04 恢复轮询：('running', '热启动测速 (2/5)')

- 2026-12-11 13:36:14 恢复轮询：('succeeded', '已完成')

- 2026-12-11 13:36:14 结果：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class1）：5 次热启动中位数 1.494s，候选得分 89.01。 未超过历史最佳 92.67。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q5", "query_score": 89.01, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.6733501099999999, "baseline_seconds": 73.403864, "effective_seconds": 2.1672711099999997, "effective_speedup": 33.86925782441681, "index_build_seconds": 134.670022, "measured_runs_ms": [1520.528, 1493.921, 1492.31, 1494.821, 1482.026], "raw_speedup": 49.13503726100644, "setup_amortization_runs": 200, "setup_seconds": 134.670022, "speedup": 49.13503726100644, "statistics_build_seconds": 0.0, "tuned_seconds": 1.493921, "warmup_ms": 13736.53}}

- 2026-12-11 13:37:03 本机实际学生索引已准备：

- 2026-12-11 13:37:08 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "enable_parallel_hash": "on", "jit": "off", "maintenance_work_mem": "256MB", "max_parallel_workers": "1", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "16MB", "work_mem": "64MB"}

- 2026-12-11 13:37:35 本机实际学生索引已准备：idx_2024201568_q5_customer_nation,idx_2024201568_q5_order_supplier,idx_2024201568_q5_orders_1994
