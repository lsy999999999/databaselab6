# Q21：结合ICS、索引、查询优化与公开资料

用户目标每题93+；正式平台测速为依据。本机只看预估计划、准备实际索引/参数及必要正确性/数据检查，不用波动大的本机时延排名。所有正式候选、规则拒绝及失败原因持续记录。

- 2026-12-10 01:54:34 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 01:55:50 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_order_cover,idx_2024201568_q21_finished

- 2026-12-10 01:55:50 首组索引准备完成；不进行本机性能排名，下一步只看预估计划并正式提交。

- 2026-12-10 01:57:26 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 01:57:27 第1轮已接受：judge_kLJI6lfmuRiDtZY2

- 2026-12-10 01:57:27 第1轮：('queued', '已排队')

- 2026-12-10 01:57:38 第1轮：('running', '构建学生索引')

- 2026-12-10 02:01:21 第1轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 02:01:31 第1轮：('running', '热启动测速 (3/5)')

- 2026-12-10 02:01:41 第1轮：('succeeded', '已完成')

- 2026-12-10 02:01:41 第1轮结果：{"best_updated": true, "historical_best_score": 91.99, "message": "TPCH_Q21 官方评测完成（节点 judge-class2）：5 次热启动中位数 3.072s，候选得分 91.99。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q21", "query_score": 91.99, "status": "accepted", "timing": {"amortized_setup_seconds": 1.1242945949999998, "baseline_seconds": 153.683658, "effective_seconds": 4.1965115950000005, "effective_speedup": 36.62176417744414, "index_build_seconds": 224.858919, "measured_runs_ms": [3049.039, 3047.024, 3072.217, 3073.609, 3090.255], "raw_speedup": 50.0236988467937, "setup_amortization_runs": 200, "setup_seconds": 224.858919, "speedup": 50.0236988467937, "statistics_build_seconds": 0.0, "tuned_seconds": 3.072217, "warmup_ms": 10606.171}}

- 2026-12-10 02:03:25 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "512MB", "work_mem": "64MB"}

- 2026-12-10 02:03:27 第2轮已接受：judge_b8UMX6T5oOen66hD

- 2026-12-10 02:03:27 第2轮：('running', '启动 2C/4GiB 隔离评测容器')

- 2026-12-10 02:03:37 第2轮：('running', '构建学生索引')

- 2026-12-10 02:04:45 通过工作台同一诊断接口保存一次实际计划，只用行数/读页/回表/落盘信息，不以该本机时延比较候选。

- 2026-12-10 02:06:40 第2轮：('running', '第 1 轮冷启动正确性校验')

- 首版官方91.99，热3.072217s、建设224.858919s、有效4.196511595s；距离93有效预算约差0.109s。只做过一次工作台实际计划诊断，不做本机候选时延排名。
- 实际诊断：734523次反连接索引探查、66378条通过反连接后再做存在性检查，最终39448条明细/4009个供应商名称组。所有明细/完成订单索引Heap Fetches=0，无临时读写，哈希1个batch，峰值约131904KiB。
- 主要PG缓存外读页来自反连接覆盖索引220982块（约1.686GiB累计读取），后续存在性检查读页0，支持即时页复用。PG读页不等于SSD读取。官方热3.07s，本机诊断约9.42s，说明不能把本机时延当官方成绩。
- 第二版只传供应商编号、按编号先计数再取名称，降低大哈希中的宽字符串；同名供应商最终重新按名称汇总。扩展小数据9项边界一致，预估计划仍保留并行Hash Join/Index Only Scan。

- 2026-12-10 02:07:00 第2轮：('running', '热启动测速 (3/5)')

- 2026-12-10 02:07:10 第2轮：('succeeded', '已完成')

- 2026-12-10 02:07:10 第2轮结果：{"best_updated": true, "historical_best_score": 92.91, "message": "TPCH_Q21 官方评测完成（节点 judge-class3）：5 次热启动中位数 3.139s，候选得分 92.91。 已刷新历史最佳！", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q21", "query_score": 92.91, "status": "accepted", "timing": {"amortized_setup_seconds": 0.9589326, "baseline_seconds": 153.683658, "effective_seconds": 4.0974946, "effective_speedup": 37.50673838593955, "index_build_seconds": 191.78652, "measured_runs_ms": [3135.273, 3138.562, 3156.316, 3136.249, 3153.043], "raw_speedup": 48.966264805347166, "setup_amortization_runs": 200, "setup_seconds": 191.78652, "speedup": 48.966264805347166, "statistics_build_seconds": 0.0, "tuned_seconds": 3.138562, "warmup_ms": 11283.378}}

- 2026-12-10 02:07:25 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "128MB", "work_mem": "64MB"}

- 2026-12-10 02:07:26 第3轮已接受：judge_uGFNTB9-jojRHAPq

- 2026-12-10 02:07:27 第3轮：('running', '评测机已领单')

- 2026-12-10 02:07:37 第3轮：('running', '构建学生索引')

- 2026-12-10 02:10:39 第3轮：('running', '第 1 轮冷启动正确性校验')

- 2026-12-10 02:10:49 第3轮：('running', '热启动测速 (1/5)')

- 2026-12-10 02:10:59 第3轮：('running', '热启动测速 (4/5)')

- 2026-12-10 02:11:10 第3轮：('succeeded', '已完成')

- 2026-12-10 02:11:10 第3轮结果：{"best_updated": true, "historical_best_score": 97.18, "message": "TPCH_Q21 官方评测完成（节点 judge-class2）：5 次热启动中位数 2.719s，候选得分 97.18。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q21", "query_score": 97.18, "status": "accepted", "timing": {"amortized_setup_seconds": 0.9502745450000001, "baseline_seconds": 153.683658, "effective_seconds": 3.669449545, "effective_speedup": 41.88193790793763, "index_build_seconds": 190.054909, "measured_runs_ms": [2744.722, 2725.616, 2719.175, 2629.386, 2680.182], "raw_speedup": 56.51848740886483, "setup_amortization_runs": 200, "setup_seconds": 190.054909, "speedup": 56.51848740886483, "statistics_build_seconds": 0.0, "tuned_seconds": 2.719175, "warmup_ms": 11312.508}}

- 2026-12-10 02:11:15 实际参数已核对：{"default_statistics_target": "100", "effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "random_page_cost": "0.5", "shared_buffers": "128MB", "work_mem": "64MB"}

- 2026-12-10 02:11:17 本机实际学生索引已准备：idx_2024201568_q21_late_supplier,idx_2024201568_q21_order_cover,idx_2024201568_q21_finished

- 2026-12-10 02:11:18 最高分版本已保存并同步：{"official_correctness": true, "catalog_matches_best": true, "manifest_valid": true, "best_score": 97.18, "target93_reached": true, "task_id": "judge_uGFNTB9-jojRHAPq"}

- 2026-12-10 02:23:55 收尾：3次官方均正确且终结，最高97.18；已接受清单逐字匹配保存文件并重新验证有效。当前共享本机为Q9，Q21 FINAL_*为当时恢复快照；最高SQL/配置/目录/清单和平台历史成绩保留。
