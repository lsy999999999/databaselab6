# Q21 Gemini建议实测

原最高分和完整冻结历史保留。新候选只经合规接口提交，云端正确性/5次中位数/建设摊销是判断依据。

- 2026-12-10 16:30:01 测试Gemini局部索引替换覆盖索引：保持原最佳SQL，移除全量日期覆盖，新增(order,supplier)迟到局部索引；EXISTS预期走内置主键。32MB为原建议第一组，fillfactor已知课程不允许所以省略。

- 2026-12-10 16:30:06 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "32MB", "work_mem": "64MB"}

- 2026-12-10 16:31:20 初次目录DDL重建被接口简写解析器拒绝（unknown column l_receiptdate > l_commitdate）：括号WHERE谓词误判，未启动正式提交。改用此前成功的无外围括号CREATE INDEX标准简写，不改索引语义，保留拒绝记录。

- 2026-12-10 16:32:50 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_finished,idx_2024201568_q21_late_order

- 2026-12-10 16:36:22 第1轮已接受：judge_pnz6QP4r3jmBEHam

- 2026-12-10 16:36:22 第1轮：('queued', '已排队')

- 2026-12-10 16:36:52 第1轮：('running', '构建学生索引')

- 2026-12-10 16:47:32 恢复核对第1轮任务：judge_pnz6QP4r3jmBEHam

- 2026-12-10 16:47:32 恢复轮询：('succeeded', '已完成')

- 2026-12-10 16:47:32 结果：{"best_updated": true, "historical_best_score": 98.22, "message": "TPCH_Q21 官方评测完成（节点 judge-class1）：5 次热启动中位数 2.774s，候选得分 98.22。 已刷新历史最佳！", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q21", "query_score": 98.22, "status": "accepted", "timing": {"amortized_setup_seconds": 0.798856035, "baseline_seconds": 153.683658, "effective_seconds": 3.572969035, "effective_speedup": 43.01287150673558, "index_build_seconds": 159.771207, "measured_runs_ms": [3419.191, 2794.45, 2756.066, 2774.113, 2765.669], "raw_speedup": 55.3992061606719, "setup_amortization_runs": 200, "setup_seconds": 159.771207, "speedup": 55.3992061606719, "statistics_build_seconds": 0.0, "tuned_seconds": 2.774113, "warmup_ms": 21172.952}}

- 2026-12-10 16:56:22 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "64MB", "work_mem": "64MB"}

- 2026-12-10 16:57:05 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_finished,idx_2024201568_q21_late_order

- 2026-12-10 16:57:45 第2轮等待提交间隔27s

- 2026-12-10 16:58:12 第2轮已接受：judge_0YNCs4_gLWHTh4OG

- 2026-12-10 16:58:12 第2轮：('queued', '已排队')

- 2026-12-10 16:58:23 第2轮：('running', '构建学生索引')

- 2026-12-10 17:00:56 第2轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 17:01:16 第2轮：('running', '热启动测速 (1/5)')

- 2026-12-10 17:01:26 第2轮：('running', '热启动测速 (4/5)')

- 2026-12-10 17:01:36 第2轮：('succeeded', '已完成')

- 2026-12-10 17:01:36 第2轮结果：{"best_updated": false, "historical_best_score": 98.22, "message": "TPCH_Q21 官方评测完成（节点 judge-class3）：5 次热启动中位数 2.861s，候选得分 97.19。 未超过历史最佳 98.22。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q21", "query_score": 97.19, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.80699927, "baseline_seconds": 153.683658, "effective_seconds": 3.66809327, "effective_speedup": 41.89742372608753, "index_build_seconds": 161.399854, "measured_runs_ms": [3616.488, 2855.142, 2819.829, 2861.094, 2868.006], "raw_speedup": 53.714997829501584, "setup_amortization_runs": 200, "setup_seconds": 161.399854, "speedup": 53.714997829501584, "statistics_build_seconds": 0.0, "tuned_seconds": 2.861094, "warmup_ms": 20804.495}}
