# Q5 第六轮：缓存邻域、最终方案诊断与系统文献复核

保留92.16最佳。计划顺序提交16/24/48MiB；其他SQL、索引、参数固定。先诊断现有32MiB，不并发运行本机数据库性能实验。

- 12:44:07 登录成功；当前没有未完成官方任务。

- 12:44:25 第19轮：缓存16MiB已实际生效，开始精确结果校验和正式提交。

- 12:44:28 第19轮已接受，任务judge_lP3lbbEbyN1wrR8R。

- 12:44:28 第19轮：('queued', '已排队')

- 12:44:43 第19轮：('running', '构建学生索引')

- 12:46:14 第19轮：('running', '第 1 轮冷启动正确性校验')

- 12:46:29 第19轮：('running', '热启动测速 (4/5)')

- 12:46:44 第19轮：('succeeded', '已完成')

- 12:46:44 第19轮完成：{"best_updated": true, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class2）：5 次热启动中位数 1.451s，候选得分 92.67。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q5", "query_score": 92.67, "status": "accepted", "timing": {"amortized_setup_seconds": 0.517972455, "baseline_seconds": 73.403864, "effective_seconds": 1.969316455, "effective_speedup": 37.273777819522664, "index_build_seconds": 103.594491, "measured_runs_ms": [1491.672, 1459.759, 1445.869, 1438.691, 1451.344], "raw_speedup": 50.57647532218413, "setup_amortization_runs": 200, "setup_seconds": 103.594491, "speedup": 50.57647532218413, "statistics_build_seconds": 0.0, "tuned_seconds": 1.451344, "warmup_ms": 11981.269}}

- 12:46:50 第20轮：缓存24MiB已实际生效，开始精确结果校验和正式提交。

- 12:49:30 第20轮已接受，任务judge_SHZnO1panNOzTiUm。

- 12:49:30 第20轮：('queued', '已排队')

- 12:49:45 第20轮：('running', '构建学生索引')

- 12:51:16 第20轮：('running', '第 1 轮冷启动正确性校验')

- 12:51:31 第20轮：('running', '热启动测速 (3/5)')

- 12:51:47 第20轮：('succeeded', '已完成')

- 12:51:47 第20轮完成：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class2）：5 次热启动中位数 1.491s，候选得分 91.85。 未超过历史最佳 92.67。", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q5", "query_score": 91.85, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.520791455, "baseline_seconds": 73.403864, "effective_seconds": 2.011895455, "effective_speedup": 36.48492958099555, "index_build_seconds": 104.158291, "measured_runs_ms": [1520.807, 1491.104, 1483.535, 1491.245, 1479.13], "raw_speedup": 49.22786338176277, "setup_amortization_runs": 200, "setup_seconds": 104.158291, "speedup": 49.22786338176277, "statistics_build_seconds": 0.0, "tuned_seconds": 1.491104, "warmup_ms": 11961.62}}

- 12:51:52 第21轮：缓存48MiB已实际生效，开始精确结果校验和正式提交。

- 12:54:32 第21轮已接受，任务judge_RBWs3TDYqc3mzUFt。

- 12:54:32 第21轮：('queued', '已排队')

- 12:54:47 第21轮：('running', '构建学生索引')

- 12:56:18 第21轮：('running', '第 1 轮冷启动正确性校验')

- 12:56:33 第21轮：('running', '热启动测速 (4/5)')

- 12:56:48 第21轮：('succeeded', '已完成')

- 12:56:48 第21轮完成：{"best_updated": false, "historical_best_score": 92.67, "message": "TPCH_Q5 官方评测完成（节点 judge-class1）：5 次热启动中位数 1.631s，候选得分 89.32。 未超过历史最佳 92.67。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q5", "query_score": 89.32, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.51856936, "baseline_seconds": 73.403864, "effective_seconds": 2.14943636, "effective_speedup": 34.150284868168875, "index_build_seconds": 103.713872, "measured_runs_ms": [1678.774, 1630.18, 1626.491, 1634.638, 1630.867], "raw_speedup": 45.00910497299902, "setup_amortization_runs": 200, "setup_seconds": 103.713872, "speedup": 45.00910497299902, "statistics_build_seconds": 0.0, "tuned_seconds": 1.630867, "warmup_ms": 11963.582}}

- 最终最高92.67，90目标达到：True；已同步最佳本机实际参数、原窄索引及平台草稿，精确金额/清单再验证通过，无未完成正式任务。

- 12:57:06 全部缓存候选已完成；最高分环境与平台草稿恢复并再次验证。

- 课程接口拒绝enable_sort；会话计划/正确性筛选完成，但不能作为官方配置提交。未绕过，最高分环境保持。
