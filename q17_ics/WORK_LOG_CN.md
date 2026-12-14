# Q17重新调优：结合数据与计算机系统

起点官方91.91，热中位83.247ms，索引0.872904s，有效87.61152ms。先还原Q17环境，再测缓存工作集、CPU/页访问和SQL结构；真实金额精确校验，允许候选直接官方提交。

Q5完整性已核对并保留，入口../q5_r90/ARTIFACT_INVENTORY_CN.md。

- 13:50:54 Q5当前目录与官方92.67复现文件已保存；切换共享本机环境到Q17。

- 13:51:23 Q5当前目录与官方92.67复现文件已保存；切换共享本机环境到Q17。

- 13:51:35 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "1GB", "work_mem": "32MB"}

- 13:51:36 Q17原小索引和参数已恢复；课程内置索引保持，无额外统计，Q5官方成绩/复现材料保留。

- 13:53:01 实际目标数据分布：{"rows" : 61385, "parts" : 2044, "distinct_heap_blocks" : 59749, "quantity_min" : 1.00, "quantity_max" : 50.00, "fractional_quantity_rows" : 0, "nan_quantity_rows" : 0, "price_min" : 922.98, "price_max" : 104649.00, "part_count_distribution" : {"min" : 13, "max" : 50, "avg" : 30.0318003913894325}}

- 13:53:01 基线诊断：{"run": 1, "execution_ms": 224.966, "wall_seconds": 0.29266870953142643, "buffers": {"Shared Hit Blocks": 67526, "Shared Read Blocks": 0, "Shared Dirtied Blocks": 0, "Shared Written Blocks": 0, "Local Hit Blocks": 0, "Local Read Blocks": 0, "Local Dirtied Blocks": 0, "Local Written Blocks": 0, "Temp Read Blocks": 0, "Temp Written Blocks": 0}, "cpu_delta": {"usage_usec": 291610, "user_usec": 240691, "system_usec": 50919}, "io_delta": {"254:0": {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0, "dbytes": 0, "dios": 0}}}

- 13:53:02 基线诊断：{"run": 2, "execution_ms": 81.084, "wall_seconds": 0.12811420764774084, "buffers": {"Shared Hit Blocks": 67526, "Shared Read Blocks": 0, "Shared Dirtied Blocks": 0, "Shared Written Blocks": 0, "Local Hit Blocks": 0, "Local Read Blocks": 0, "Local Dirtied Blocks": 0, "Local Written Blocks": 0, "Temp Read Blocks": 0, "Temp Written Blocks": 0}, "cpu_delta": {"usage_usec": 127769, "user_usec": 86453, "system_usec": 41316}, "io_delta": {"254:0": {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0, "dbytes": 0, "dios": 0}}}

- 13:53:02 基线诊断：{"run": 3, "execution_ms": 82.981, "wall_seconds": 0.13030062429606915, "buffers": {"Shared Hit Blocks": 67526, "Shared Read Blocks": 0, "Shared Dirtied Blocks": 0, "Shared Written Blocks": 0, "Local Hit Blocks": 0, "Local Read Blocks": 0, "Local Dirtied Blocks": 0, "Local Written Blocks": 0, "Temp Read Blocks": 0, "Temp Written Blocks": 0}, "cpu_delta": {"usage_usec": 127031, "user_usec": 90595, "system_usec": 36436}, "io_delta": {"254:0": {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0, "dbytes": 0, "dios": 0}}}

- 13:53:02 基线诊断：{"run": 4, "execution_ms": 92.349, "wall_seconds": 0.1433460833504796, "buffers": {"Shared Hit Blocks": 67526, "Shared Read Blocks": 0, "Shared Dirtied Blocks": 0, "Shared Written Blocks": 0, "Local Hit Blocks": 0, "Local Read Blocks": 0, "Local Dirtied Blocks": 0, "Local Written Blocks": 0, "Temp Read Blocks": 0, "Temp Written Blocks": 0}, "cpu_delta": {"usage_usec": 136590, "user_usec": 109590, "system_usec": 27001}, "io_delta": {"254:0": {"rbytes": 0, "wbytes": 0, "rios": 0, "wios": 0, "dbytes": 0, "dios": 0}}}

- 13:55:51 SQL筛选：{"name": "window", "sequence": 1, "runs": [{"execution_ms": 359.452, "wall_seconds": 0.45547929126769304}, {"execution_ms": 62.341, "wall_seconds": 0.11711562518030405}, {"execution_ms": 55.397, "wall_seconds": 0.11524929106235504}, {"execution_ms": 56.596, "wall_seconds": 0.11786145810037851}], "warm_median_ms": 56.596, "exact_decimal": true}

- 13:55:52 SQL筛选：{"name": "aggregate", "sequence": 2, "runs": [{"execution_ms": 98.968, "wall_seconds": 0.1625293754041195}, {"execution_ms": 76.412, "wall_seconds": 0.12107674963772297}, {"execution_ms": 70.535, "wall_seconds": 0.11402225028723478}, {"execution_ms": 81.899, "wall_seconds": 0.13661287538707256}], "warm_median_ms": 76.412, "exact_decimal": true}

- 13:55:52 SQL筛选：{"name": "lateral_window", "sequence": 3, "runs": [{"execution_ms": 53.055, "wall_seconds": 0.10353462491184473}, {"execution_ms": 52.265, "wall_seconds": 0.10133741702884436}, {"execution_ms": 53.493, "wall_seconds": 0.12005654163658619}, {"execution_ms": 52.547, "wall_seconds": 0.102248708717525}], "warm_median_ms": 52.547, "exact_decimal": true}

- 13:55:53 SQL筛选：{"name": "lateral_sum", "sequence": 4, "runs": [{"execution_ms": 52.952, "wall_seconds": 0.10727949999272823}, {"execution_ms": 54.189, "wall_seconds": 0.10445445869117975}, {"execution_ms": 60.738, "wall_seconds": 0.111608000472188}, {"execution_ms": 55.343, "wall_seconds": 0.09742020908743143}], "warm_median_ms": 55.343, "exact_decimal": true}

- 13:55:53 SQL筛选：{"name": "lateral_twopass", "sequence": 5, "runs": [{"execution_ms": 62.533, "wall_seconds": 0.10844058264046907}, {"execution_ms": 54.565, "wall_seconds": 0.09615670796483755}, {"execution_ms": 52.519, "wall_seconds": 0.10241641663014889}, {"execution_ms": 54.709, "wall_seconds": 0.1017008749768138}], "warm_median_ms": 54.565, "exact_decimal": true}

- 13:55:54 SQL筛选：{"name": "array_record", "sequence": 6, "runs": [{"execution_ms": 57.42, "wall_seconds": 0.1074202498421073}, {"execution_ms": 53.069, "wall_seconds": 0.09962624963372946}, {"execution_ms": 53.238, "wall_seconds": 0.1058655409142375}, {"execution_ms": 54.581, "wall_seconds": 0.1126466654241085}], "warm_median_ms": 53.238, "exact_decimal": true}

- 13:55:54 SQL筛选：{"name": "array_batch", "sequence": 7, "runs": [{"execution_ms": 63.049, "wall_seconds": 0.11077012494206429}, {"execution_ms": 62.835, "wall_seconds": 0.11057658400386572}, {"execution_ms": 63.995, "wall_seconds": 0.11372833326458931}, {"execution_ms": 71.123, "wall_seconds": 0.1219365419819951}], "warm_median_ms": 63.995, "exact_decimal": true}

- 13:55:55 SQL筛选：{"name": "window", "sequence": 8, "runs": [{"execution_ms": 60.512, "wall_seconds": 0.10710200015455484}, {"execution_ms": 62.091, "wall_seconds": 0.11207012459635735}, {"execution_ms": 63.656, "wall_seconds": 0.11130195762962103}, {"execution_ms": 61.906, "wall_seconds": 0.11138712521642447}], "warm_median_ms": 62.091, "exact_decimal": true}

- 13:56:53 课程接口拒绝并行门槛参数：HTTP 400: {"ok": false, "error": "Parameter 'min_parallel_index_scan_size' has an invalid or unsafe value.; Parameter 'min_parallel_table_scan_size' has an invalid or unsafe value."}

- 13:57:59 并行门槛参数在课程表单中明确列为允许项；改用有效的8kB内存值后接口接受，准备实测。

- 14:00:48 并行参数下SQL实测：{"name": "window", "sequence": 1, "runs": [{"execution_ms": 409.642, "wall_seconds": 0.5079545425251126}, {"execution_ms": 79.486, "wall_seconds": 0.15944708418101072}, {"execution_ms": 71.941, "wall_seconds": 0.14232858456671238}, {"execution_ms": 74.333, "wall_seconds": 0.13698762468993664}], "warm_median_ms": 74.333, "exact_decimal": true}

- 14:00:49 并行参数下SQL实测：{"name": "lateral_window", "sequence": 2, "runs": [{"execution_ms": 66.591, "wall_seconds": 0.11628408450633287}, {"execution_ms": 63.104, "wall_seconds": 0.12006495799869299}, {"execution_ms": 63.303, "wall_seconds": 0.1213811244815588}, {"execution_ms": 59.494, "wall_seconds": 0.11097470950335264}], "warm_median_ms": 63.104, "exact_decimal": true}

- 14:00:49 并行参数下SQL实测：{"name": "lateral_sum", "sequence": 3, "runs": [{"execution_ms": 64.388, "wall_seconds": 0.12419316545128822}, {"execution_ms": 77.649, "wall_seconds": 0.14557816553860903}, {"execution_ms": 70.557, "wall_seconds": 0.13272804114967585}, {"execution_ms": 57.683, "wall_seconds": 0.10915625002235174}], "warm_median_ms": 70.557, "exact_decimal": true}

- 14:00:50 并行参数下SQL实测：{"name": "array_record", "sequence": 4, "runs": [{"execution_ms": 52.394, "wall_seconds": 0.10204212553799152}, {"execution_ms": 52.457, "wall_seconds": 0.0986949997022748}, {"execution_ms": 53.285, "wall_seconds": 0.10944058280438185}, {"execution_ms": 57.108, "wall_seconds": 0.11192033439874649}], "warm_median_ms": 53.285, "exact_decimal": true}

- 14:00:50 并行参数下SQL实测：{"name": "group_array_record", "sequence": 5, "runs": [{"execution_ms": 64.087, "wall_seconds": 0.11410591658204794}, {"execution_ms": 72.585, "wall_seconds": 0.1255087498575449}, {"execution_ms": 104.942, "wall_seconds": 0.16815325058996677}, {"execution_ms": 66.62, "wall_seconds": 0.12168087437748909}], "warm_median_ms": 72.585, "exact_decimal": true}

- 14:00:51 并行参数下SQL实测：{"name": "group_array_inline", "sequence": 6, "runs": [{"execution_ms": 78.95, "wall_seconds": 0.12951070815324783}, {"execution_ms": 61.035, "wall_seconds": 0.11086391564458609}, {"execution_ms": 70.311, "wall_seconds": 0.11936279200017452}, {"execution_ms": 68.703, "wall_seconds": 0.12293979153037071}], "warm_median_ms": 68.703, "exact_decimal": true}

- 14:00:52 并行参数下SQL实测：{"name": "means_lateral", "sequence": 7, "runs": [{"execution_ms": 58.374, "wall_seconds": 0.16273287497460842}, {"execution_ms": 55.057, "wall_seconds": 0.10003870911896229}, {"execution_ms": 55.347, "wall_seconds": 0.09863454196602106}, {"execution_ms": 53.457, "wall_seconds": 0.10036333464086056}], "warm_median_ms": 55.057, "exact_decimal": true}

- 14:00:52 并行参数下SQL实测：{"name": "window", "sequence": 8, "runs": [{"execution_ms": 64.046, "wall_seconds": 0.1166118336841464}, {"execution_ms": 69.33, "wall_seconds": 0.11790345795452595}, {"execution_ms": 62.702, "wall_seconds": 0.11665033269673586}, {"execution_ms": 62.264, "wall_seconds": 0.1210699575021863}], "warm_median_ms": 62.702, "exact_decimal": true}

- 14:02:01 已登录，Q17没有未结束官方任务。

- 14:02:06 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "1GB", "work_mem": "32MB"}

- 14:02:08 Q17第2轮已接受：judge_wrEJ2cukbXp61rIo

- 14:02:08 第2轮：('running', '启动 2C/4GiB 隔离评测容器')

- 14:02:18 第2轮：('running', '第 1 轮冷启动正确性校验')

- 14:02:29 第2轮：('succeeded', '已完成')

- 14:02:29 第2轮结果：{"best_updated": false, "historical_best_score": 91.91, "message": "TPCH_Q17 官方评测完成（节点 judge-class3）：5 次热启动中位数 0.085s，候选得分 91.42。 未超过历史最佳 91.91。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q17", "query_score": 91.42, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.00432633, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08960533, "effective_speedup": 566.3125173469034, "index_build_seconds": 0.865266, "measured_runs_ms": [86.067, 85.912, 85.279, 82.59, 84.553], "raw_speedup": 595.042390271931, "setup_amortization_runs": 200, "setup_seconds": 0.865266, "speedup": 595.042390271931, "statistics_build_seconds": 0.0, "tuned_seconds": 0.085279, "warmup_ms": 12902.619}}

- 14:03:38 已登录，Q17没有未结束官方任务。

- 14:03:43 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "1", "min_parallel_index_scan_size": "8kB", "min_parallel_table_scan_size": "8kB", "parallel_setup_cost": "0", "parallel_tuple_cost": "0", "random_page_cost": "1.1", "shared_buffers": "1GB", "work_mem": "32MB"}

- 14:03:45 第3轮等待平台提交间隔204秒。

- 14:06:13 批次/访问顺序对照：{"name": "control_window", "sql": "window.sql", "settings": {"max_parallel_workers_per_gather": "0"}, "runs": [{"execution_ms": 322.038, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 70.038, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 59.617, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 72.741, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 70.038, "exact_decimal": true}

- 14:06:13 批次/访问顺序对照：{"name": "batch_window_serial", "sql": "batch_window.sql", "settings": {"max_parallel_workers_per_gather": "0"}, "runs": [{"execution_ms": 56.995, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 69.329, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 56.452, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 60.114, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 60.114, "exact_decimal": true}

- 14:06:14 批次/访问顺序对照：{"name": "batch_aggregate_serial", "sql": "batch_aggregate.sql", "settings": {"max_parallel_workers_per_gather": "0"}, "runs": [{"execution_ms": 75.373, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 67.421, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 69.225, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 63.576, "shared_read_blocks": 0, "shared_hit_blocks": 67426, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 67.421, "exact_decimal": true}

- 14:06:15 批次/访问顺序对照：{"name": "batch_aggregate_bitmap", "sql": "batch_aggregate.sql", "settings": {"max_parallel_workers_per_gather": "0", "enable_indexscan": "off", "enable_indexonlyscan": "off"}, "runs": [{"execution_ms": 592.322, "shared_read_blocks": 2002, "shared_hit_blocks": 65788, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 156.07, "shared_read_blocks": 0, "shared_hit_blocks": 67790, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 117.041, "shared_read_blocks": 0, "shared_hit_blocks": 67790, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 132.712, "shared_read_blocks": 0, "shared_hit_blocks": 67790, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 132.712, "exact_decimal": true}

- 14:06:16 批次/访问顺序对照：{"name": "batch_window_bitmap", "sql": "batch_window.sql", "settings": {"max_parallel_workers_per_gather": "1", "enable_indexscan": "off", "enable_indexonlyscan": "off"}, "runs": [{"execution_ms": 144.634, "shared_read_blocks": 0, "shared_hit_blocks": 67797, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 90.334, "shared_read_blocks": 0, "shared_hit_blocks": 67797, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 143.548, "shared_read_blocks": 0, "shared_hit_blocks": 67797, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 127.679, "shared_read_blocks": 0, "shared_hit_blocks": 67797, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 127.679, "exact_decimal": true}

- 14:06:17 批次/访问顺序对照：{"name": "control_window_end", "sql": "window.sql", "settings": {"max_parallel_workers_per_gather": "0"}, "runs": [{"execution_ms": 61.291, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 60.112, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 59.154, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 60.888, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 60.112, "exact_decimal": true}

- 14:07:09 Q17第3轮已接受：judge_34356cdXYSeSBfXL

- 14:07:10 第3轮：('queued', '已排队')

- 14:07:20 第3轮：('running', '第 1 轮冷启动正确性校验')

- 14:07:30 第3轮：('succeeded', '已完成')

- 14:07:30 第3轮结果：{"best_updated": false, "historical_best_score": 91.91, "message": "TPCH_Q17 官方评测完成（节点 judge-class3）：5 次热启动中位数 0.092s，候选得分 89.80。 未超过历史最佳 91.91。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q17", "query_score": 89.8, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.004311095, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.096600095, "effective_speedup": 525.3061086534129, "index_build_seconds": 0.862219, "measured_runs_ms": [100.819, 94.431, 92.289, 91.819, 90.054], "raw_speedup": 549.8447268905287, "setup_amortization_runs": 200, "setup_seconds": 0.862219, "speedup": 549.8447268905287, "statistics_build_seconds": 0.0, "tuned_seconds": 0.092289, "warmup_ms": 12521.704}}

- 14:08:42 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "1GB", "work_mem": "32MB"}

- 14:08:43 缓存工作集对照：{"name": "cache1024_1", "cache_mb": 1024, "sql": "lateral_window.sql", "config": "cache1024_1.conf", "runs": [{"execution_ms": 296.61, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 60.171, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 56.53, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 55.538, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 56.53, "exact_decimal": true}

- 14:08:50 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "768MB", "work_mem": "32MB"}

- 14:08:53 缓存工作集对照：{"name": "cache768_2", "cache_mb": 768, "sql": "lateral_window.sql", "config": "cache768_2.conf", "runs": [{"execution_ms": 2625.339, "shared_read_blocks": 61964, "shared_hit_blocks": 5562, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 69.474, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 54.327, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 52.352, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 54.327, "exact_decimal": true}

- 14:09:00 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "32MB"}

- 14:09:01 缓存工作集对照：{"name": "cache512_3", "cache_mb": 512, "sql": "lateral_window.sql", "config": "cache512_3.conf", "runs": [{"execution_ms": 586.566, "shared_read_blocks": 61964, "shared_hit_blocks": 5562, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 65.119, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 54.876, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 53.22, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 54.876, "exact_decimal": true}

- 14:09:06 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "256MB", "work_mem": "32MB"}

- 14:09:08 缓存工作集对照：{"name": "cache256_4", "cache_mb": 256, "sql": "lateral_window.sql", "config": "cache256_4.conf", "runs": [{"execution_ms": 437.73, "shared_read_blocks": 62363, "shared_hit_blocks": 5163, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 130.01, "shared_read_blocks": 61745, "shared_hit_blocks": 5781, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 135.886, "shared_read_blocks": 61755, "shared_hit_blocks": 5771, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 141.338, "shared_read_blocks": 61753, "shared_hit_blocks": 5773, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 135.886, "exact_decimal": true}

- 14:09:14 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "1GB", "work_mem": "32MB"}

- 14:09:16 缓存工作集对照：{"name": "cache1024_5", "cache_mb": 1024, "sql": "lateral_window.sql", "config": "cache1024_5.conf", "runs": [{"execution_ms": 717.083, "shared_read_blocks": 61964, "shared_hit_blocks": 5562, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 70.181, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 57.677, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}, {"execution_ms": 61.286, "shared_read_blocks": 0, "shared_hit_blocks": 67526, "temp_read_blocks": 0, "temp_written_blocks": 0}], "warm_median_ms": 61.286, "exact_decimal": true}

- 14:10:56 已登录，Q17没有未结束官方任务。

- 14:11:03 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "32MB"}

- 14:11:05 第4轮等待平台提交间隔65秒。

- 14:12:11 Q17第4轮已接受：judge_R3wWnOdH41aMLUW8

- 14:12:11 第4轮：('running', '启动 2C/4GiB 隔离评测容器')

- 14:12:21 第4轮：('running', '第 1 轮冷启动正确性校验')

- 14:12:31 第4轮：('succeeded', '已完成')

- 14:12:31 第4轮结果：{"best_updated": true, "historical_best_score": 92.5, "message": "TPCH_Q17 官方评测完成（节点 judge-class2）：5 次热启动中位数 0.081s，候选得分 92.50。 已刷新历史最佳！", "node_id": "judge-class2", "ok": true, "query_id": "tpch_q17", "query_score": 92.5, "status": "accepted", "timing": {"amortized_setup_seconds": 0.00430392, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08523692000000001, "effective_speedup": 595.3361524560015, "index_build_seconds": 0.860784, "measured_runs_ms": [89.282, 82.012, 80.933, 79.702, 78.832], "raw_speedup": 626.9954159613508, "setup_amortization_runs": 200, "setup_seconds": 0.860784, "speedup": 626.9954159613508, "statistics_build_seconds": 0.0, "tuned_seconds": 0.080933, "warmup_ms": 13686.323}}

- 14:12:37 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "32MB"}

- 14:12:39 第5轮等待平台提交间隔273秒。

- 目前已完成的正式对照：第2轮逐零件窗口91.42，第3轮允许并行扫描89.80，第4轮原窗口+512MiB缓存92.50，刷新原91.91；第5/6轮仍按平台提交间隔继续。跨节点不把微小分差全部归因缓存。
- 容量拐点：1GiB/768MiB/512MiB后续PG读块0；256MiB后续每次61745/61755/61753块，后续中位135.886ms，对照512MiB54.876ms。定位到容量未命中，而不是SSD一定读盘。
- 窗口/局部分块/数组、预聚合、位图堆访问等SQL均真实Decimal检查；10版×4种只读边界共40项独立案例一致。位图两版本地约128–133ms，未送官方。无新建明细大索引。

- 14:17:13 Q17第5轮已接受：judge_m0xXf_vCPOOTmrQj

- 14:17:13 第5轮：('queued', '已排队')

- 14:17:23 第5轮：('running', '第 1 轮冷启动正确性校验')

- 14:17:33 第5轮：('succeeded', '已完成')

- 14:17:33 第5轮结果：{"best_updated": false, "historical_best_score": 92.5, "message": "TPCH_Q17 官方评测完成（节点 judge-class1）：5 次热启动中位数 0.083s，候选得分 92.01。 未超过历史最佳 92.50。", "node_id": "judge-class1", "ok": true, "query_id": "tpch_q17", "query_score": 92.01, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.0043397950000000005, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08718779500000001, "effective_speedup": 582.01517769775, "index_build_seconds": 0.867959, "measured_runs_ms": [85.2, 82.664, 82.848, 83.33, 81.893], "raw_speedup": 612.5026554654307, "setup_amortization_runs": 200, "setup_seconds": 0.867959, "speedup": 612.5026554654307, "statistics_build_seconds": 0.0, "tuned_seconds": 0.082848, "warmup_ms": 13984.662}}

- 14:17:38 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "32MB"}

- 14:17:41 第6轮等待平台提交间隔273秒。

- 14:21:20 低阈值JIT接口拒绝，保留记录，不作为提交候选：HTTP 400: {"ok": false, "error": "Parameter 'jit_above_cost' is not allowed."}

- 14:22:15 Q17第6轮已接受：judge_RasxenwthIVZi8Hp

- 14:22:15 第6轮：('queued', '已排队')

- 14:22:25 第6轮：('running', '第 1 轮冷启动正确性校验')

- 14:22:35 第6轮：('succeeded', '已完成')

- 14:22:35 第6轮结果：{"best_updated": false, "historical_best_score": 92.5, "message": "TPCH_Q17 官方评测完成（节点 judge-class3）：5 次热启动中位数 0.086s，候选得分 91.36。 未超过历史最佳 92.50。", "node_id": "judge-class3", "ok": true, "query_id": "tpch_q17", "query_score": 91.36, "status": "accepted_not_best", "timing": {"amortized_setup_seconds": 0.004338369999999999, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08985937, "effective_speedup": 564.7115042092996, "index_build_seconds": 0.867674, "measured_runs_ms": [86.984, 86.263, 85.521, 83.332, 84.678], "raw_speedup": 593.3585902877657, "setup_amortization_runs": 200, "setup_seconds": 0.867674, "speedup": 593.3585902877657, "statistics_build_seconds": 0.0, "tuned_seconds": 0.085521, "warmup_ms": 13220.269}}

- 14:22:40 已核对实际参数：{"effective_cache_size": "3GB", "jit": "off", "maintenance_work_mem": "512MB", "max_parallel_workers": "2", "max_parallel_workers_per_gather": "0", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "32MB"}

- 14:22:42 已恢复最终最高分：{"query_id": "tpch_q17", "official_score": 92.5, "status": "completed_improved", "task_id": "judge_R3wWnOdH41aMLUW8", "timing": {"amortized_setup_seconds": 0.00430392, "baseline_seconds": 50.744620000000005, "effective_seconds": 0.08523692000000001, "effective_speedup": 595.3361524560015, "index_build_seconds": 0.860784, "measured_runs_ms": [89.282, 82.012, 80.933, 79.702, 78.832], "raw_speedup": 626.9954159613508, "setup_amortization_runs": 200, "setup_seconds": 0.860784, "speedup": 626.9954159613508, "statistics_build_seconds": 0.0, "tuned_seconds": 0.080933, "warmup_ms": 13686.323}, "files": {"sql": "window.sql", "config": "cache512_3.conf", "manifest": "ics_window_cache512_manifest.yaml", "official_receipt": "official_result_4_raw.json", "catalog": "ics_window_cache512_catalog.json"}, "local_state": "Local actual settings, Q17 partial index and platform draft match highest official Q17 version; exact Decimal and manifest checks passed. No pending official Q17 task. Q5 saved best remains92.67, shared local database now serves Q17."}

- 01:13:58 已登录，Q17没有未结束官方任务。

## 本轮完成汇总

2026-12-09完成全部5次新官方（第2–6轮），2026-12-10复核当前本机和平台草稿：逐零件窗口91.42、并行窗口89.80、原窗口512MiB92.50、动态批次窗口512MiB92.01、逐零件窗口512MiB91.36。均正确，最高由91.91提升到92.50。

最佳热80.933ms、建设0.860784s、统计0、有效85.236920ms，任务judge_R3wWnOdH41aMLUW8/class2。真实本机配置已恢复到512MiB查询缓存、32MiB工作内存、512MiB维护内存、query worker0/global2、JIT off；只保留64KiB零件局部学生索引与原有课程索引。精确Decimal、服务器清单和当前本机目录再次复核通过，无待完成任务。

本轮112次本地执行计划计时、40项独立语义边界和5次新官方，所有SQL/参数/计划/拒绝/原始结果/恢复核验均保留。最佳入口LATEST_BEST.json，冻结FINAL_BEST.json，最终核验FINAL_CHECKS.json，汇总REPORT_CN.md。Q5官方92.67及编号1–27轮和更早记录保留；本机共享容器目前用于Q17，Q5可按其保存清单恢复。
