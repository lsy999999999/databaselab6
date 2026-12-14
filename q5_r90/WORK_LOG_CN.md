# Q1（TPC-H Q5）调优实验记录

最后更新：2026-12-09 13:37:10（北京时间）。

## 当前结果与目标

- 状态：**当前正式最佳 92.67；当前阶段及本机状态见LATEST_BEST.json；第七轮提前去重/访问顺序/工作内存对照见round7/REPORT_CN.md。**
- 用户目标：正式评分至少90；已达到，用户已授权继续优化。
- 已确认正式最高分：**92.67**，见 `official_result_19_raw.json`。旧 `../q5/` 的 78.48 为历史版本。
- 90阈值：**有效耗时≤2.111560秒**。当前最佳 1.969316 秒，已达到。
- 有效耗时 = 5 次热运行的中位数 +（索引建设秒数 + 统计分析秒数）/ 200。
- 2 vCPU、4 GiB 内存、512 MiB共享内存；保持原题全部语义，不硬编码结果或中间数据。

## 正式评测记录

| 记录 | 主要变化 | 热运行中位数(s) | 建索引(s) | 统计(s) | 有效耗时(s) | 得分 |
|---|---|---:|---:|---:|---:|---:|
| official_final_result.json | 历史组合方案 | 2.035904 | 134.789 | 33.602 | 2.877857 | 78.48 |
| official_result_1_raw.json | 窄订单/供应商索引，最后取价格，高采样统计 | 2.211008 | 103.637 | 33.710 | 2.897743 | 78.23 |
| official_result_2_raw.json | 原 SQL，订单覆盖索引，JIT，高采样统计 | 1.880071 | 136.087 | 33.504 | 2.728026 | 80.43 |
| official_result_3_raw.json | 窄索引，等价边界，按序取价格，无额外统计 | 2.237056 | 103.060 | 0.000 | 2.752357 | 80.11 |
| official_result_4_raw.json | 行号精确定位，复用窄索引并行取价格 | 2.071665 | 119.554 | 0.000 | 2.669434 | 81.23 |
| official_result_5_raw.json | 覆盖索引，免额外统计，2 个并行工作进程 | 2.047253 | 134.969 | 0.000 | 2.722096 | 80.51 |
| official_result_6_raw.json | 窄索引，并行取价格后按明细主键去重 | 2.101337 | 104.368 | 0.000 | 2.623177 | 81.87 |
| official_result_7_raw.json | 窄索引，先按国家编号汇总后取名称 | 2.033878 | 104.377 | 0.000 | 2.555763 | 82.84 |
| official_result_8_raw.json | 第7轮相同SQL和索引，关闭JIT | 1.992573 | 103.647 | 0.000 | 2.510808 | 83.49 |
| official_result_9_raw.json | 修复公开方案同国条件，小供应商哈希并行 | 1.941189 | 103.606 | 0.000 | 2.459218 | 84.26 |
| official_result_10_raw.json | 动态国家数组预筛供应商，共享并行哈希 | 1.902122 | 104.179 | 0.000 | 2.423015 | 84.82 |
| official_result_11_raw.json | 客户/供应商双侧动态国家筛选，并行2 | 1.817952 | 103.775 | 0.000 | 2.336827 | 86.17 |
| official_result_12_raw.json | 双侧动态国家筛选，并行1对照 | 1.732987 | 103.445 | 0.000 | 2.250211 | 87.59 |
| official_result_13_raw.json | 当前SQL私有哈希，对照未胜 | 1.802004 | 104.349 | 0.000 | 2.323749 | 86.38 |
| official_result_14_raw.json | 768MiB缓存分配正式对照 | 1.722646 | 103.613 | 0.000 | 2.240713 | 87.75 |
| official_result_15_raw.json | 128MiB缓存正式对照 | 1.642120 | 103.007 | 0.000 | 2.157153 | 89.19 |
| official_result_16_raw.json | 128MiB缓存+256MiB建设内存/global1，正式90.16 | 1.584502 | 103.626 | 0.000 | 2.102632 | 90.16 |
| official_result_17_raw.json | 64MiB缓存直接正式对照 | 1.608517 | 103.699 | 0.000 | 2.127012 | 89.72 |
| official_result_18_raw.json | 32MiB缓存直接正式对照 | 1.472063 | 104.714 | 0.000 | 1.995633 | 92.16 |
| official_result_19_raw.json | 16MiB缓存直接正式对照 | 1.451344 | 103.594 | 0.000 | 1.969316 | 92.67 |
| official_result_20_raw.json | 24MiB缓存直接正式对照 | 1.491104 | 104.158 | 0.000 | 2.011895 | 91.85 |
| official_result_21_raw.json | 48MiB缓存直接正式对照 | 1.630867 | 103.714 | 0.000 | 2.149436 | 89.32 |
| official_result_22_raw.json | 提前去重键、直接按国家名汇总 | 1.641403 | 104.713 | 0.000 | 2.164969 | 89.05 |
| official_result_23_raw.json | 提前去重键、国家编号先汇总 | 1.670814 | 103.623 | 0.000 | 2.188927 | 88.63 |
| official_result_24_raw.json | 提前去重键、按订单号顺序取价格 | 1.580365 | 104.497 | 0.000 | 2.102850 | 90.16 |
| official_result_25_raw.json | 原最佳SQL、工作内存8MiB组合 | 1.612400 | 105.306 | 0.000 | 2.138928 | 89.51 |
| official_result_26_raw.json | 新底座行号覆盖索引、即时精确取价格 | 1.647289 | 119.952 | 0.000 | 2.247050 | 87.64 |
| official_result_27_raw.json | 行号覆盖索引、内置PK与并行部分聚合 | 1.672654 | 119.967 | 0.000 | 2.272488 | 87.22 |

## 已验证的变化与结论

1. 订单号优先覆盖索引：避免对约 183 万条候选明细取价格时逐行读取数据表，曾得到正式 80.43 分。索引建设约 136 秒，加统计约 33 秒，摊销约 0.848 秒。
2. 较小的 `(l_orderkey,l_suppkey)` 索引：先找约 7.3 万个合格订单/供应商对，再取价格。必须去重合格对；最后仍返回该对的每一条明细，避免重复供应商的订单被错误放大。结果已逐国家及 Decimal 金额核对。
3. 供应商号优先：约 20,037 次范围查找，比订单优先约 456,771 次查找更少，但扫描约 1,202 万索引键；本地约 3.7 秒，未胜出，已删除该索引。
4. 免高采样统计：在订单号相等条件外增加其蕴含的上下界，不改变语义，却能在默认统计下得到并行索引计划。第三次正式评测统计成本为 0，确认有效；但查询仍需 2.237 秒，80.11 分，未超最高分。
5. 串行取价格：物化合格对会使最后约 7.3 万条价格读取串行。已增加明细行号，用唯一的订单号/行号精确定位每一行，移除物化与 DISTINCT，使价格读取也并行。已精确核对结果，第四次正式 81.23 分，刷新最佳。热运行 2.071665 秒，索引 119.553865 秒，统计成本 0。
6. 缓存/建索引内存：接口明确拒绝 `shared_buffers=2GB` 和 `maintenance_work_mem=1GB`；未绕过接口。这些是历史上限检查；当前实际配置以LATEST_BEST.json指向的配置与最终核验为准。
7. 本地测量波动：同计划近期耗时大幅波动；观测到桌面和其他应用负载较高，未关闭用户应用。所有原始测量保留，最终是否提分以云端官方回执为准。
8. 不同正式候选分配到不同评测节点，分差包含节点差异；不能把跨节点结果当成严格单变量实验。

## 提交和复现注意事项

每次由本机真实目录快照生成提交清单，再校验并原样提交；提交后核对服务端接受的 manifest_text 完全相同。不要使用会生成旧快照的 submit-current-query。所有候选的 SQL、配置、清单、等价性记录和正式回执分别保留，不覆盖历史。

## 本地实验完整索引

每轮目录 `runs/<实验名>/` 保存查询、环境、参数、首次执行、后续执行的完整计划及测量摘要。首次执行不参与后续运行中位数。筛选实验只有 1 次后续运行，不能当成稳定性结论。

| 实验 | 后续运行次数 | 后续中位数(ms) | 设置 / 状态 |
|---|---:|---:|---|
| q5/runs/baseline | 3 | 48371.856 | `{}`；完成 |
| q5/runs/combined_lookup | 3 | 6020.215 | `{"work_mem":"64MB","effective_cache_size":"3GB","max_parallel_workers_per_gather":"2","jit":"off","random_page_cost":"1.1"}`；完成 |
| q5/runs/combined_statistics | 3 | 4814.054 | `{}`；完成 |
| q5/runs/final_buffers_candidate | 3 | 2829.142 | `{}`；完成 |
| q5/runs/final_with_statistics | 3 | 4799.600 | `{}`；完成 |
| q5/runs/indexes_only | 3 | 15529.622 | `{}`；完成 |
| q5/runs/parameters_only | 3 | 30772.353 | `{"work_mem":"64MB","effective_cache_size":"3GB","max_parallel_workers_per_gather":"2","jit":"off"}`；完成 |
| q5/runs/sql_only | 3 | 53294.841 | `{}`；完成 |
| q5_r90/runs/bitmap_prices_screen | 1 | 3392.482 | `{}`；完成 |
| q5_r90/runs/buffers512_nojit_screen | 1 | 2352.124 | `{"jit":"off"}`；完成 |
| q5_r90/runs/buffers512_workers1 | 3 | 8463.052 | `{"max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/buffers512_workers2 | 3 | 16440.427 | `{}`；完成 |
| q5_r90/runs/bulk_cover_screen | 1 | 6249.107 | `{}`；完成 |
| q5_r90/runs/bulk_hash_screen | 1 | 3408.219 | `{}`；完成 |
| q5_r90/runs/bulk_semijoin_merge_screen | 1 | 2980.675 | `{"enable_hashjoin":"off"}`；完成 |
| q5_r90/runs/bulk_semijoin_screen | 1 | 3524.017 | `{}`；完成 |
| q5_r90/runs/country_bulk_screen | 1 | 7813.057 | `{}`；完成 |
| q5_r90/runs/cover_bounds_parallel2_jit | 3 | 4909.074 | `{"max_parallel_workers_per_gather":"2","jit":"on"}`；完成 |
| q5_r90/runs/dynamic_bitmap_guarded_screen | 1 | 3410.496 | `{"jit":"off"}`；完成 |
| q5_r90/runs/dynamic_bitmap_screen | 1 | 16267.560 | `{"jit":"off"}`；完成 |
| q5_r90/runs/filtered_lookup_merge_screen | 1 | 34152.796 | `{"enable_hashjoin":"off"}`；完成 |
| q5_r90/runs/filtered_lookup_nested_screen | 1 | 62936.435 | `{"enable_hashjoin":"off","enable_mergejoin":"off"}`；完成 |
| q5_r90/runs/forced_order_default | 3 | 7057.615 | `{}`；完成 |
| q5_r90/runs/forced_order_nojit | 1 | 3957.749 | `{"jit":"off"}`；完成 |
| q5_r90/runs/late_fetch_jit_parallel1 | 3 | 2857.252 | `{"jit":"on","max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/late_fetch_jit_parallel2 | 3 | 4599.618 | `{"jit":"on","max_parallel_workers_per_gather":"2"}`；完成 |
| q5_r90/runs/late_fetch_keys_parallel1 | 3 | 3023.767 | `{"max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/late_fetch_keys_parallel2 | 3 | 2855.261 | `{}`；完成 |
| q5_r90/runs/late_fetch_parallel1 | 3 | 1612.102 | `{"max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/late_fetch_parallel2 | 3 | 2343.474 | `{}`；完成 |
| q5_r90/runs/late_fetch_serial | 3 | 3519.943 | `{"max_parallel_workers_per_gather":"0"}`；完成 |
| q5_r90/runs/narrow_bounds_ordered_jit | 3 | 11098.810 | `{"jit":"on","max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/narrow_bounds_ordered_nojit | 3 | 4206.330 | `{"jit":"off","max_parallel_workers_per_gather":"1"}`；完成 |
| q5_r90/runs/order_bounds_default_nojit | 1 | 2503.341 | `{"jit":"off"}`；完成 |
| q5_r90/runs/order_bounds_workers1_jit | 3 | 2385.652 | `{"max_parallel_workers_per_gather":"1","jit":"on"}`；完成 |
| q5_r90/runs/order_bounds_workers1_nojit | 3 | 4653.962 | `{"max_parallel_workers_per_gather":"1","jit":"off"}`；完成 |
| q5_r90/runs/original_cost_calibrated | 3 | 11575.543 | `{}`；完成 |
| q5_r90/runs/original_jit_low_random | 3 | 1434.253 | `{"jit":"on","random_page_cost":"0.5"}`；完成 |
| q5_r90/runs/original_jit_private_hash | 3 | 2131.160 | `{"jit":"on","enable_parallel_hash":"off"}`；完成 |
| q5_r90/runs/original_jit_serial | 3 | 3156.398 | `{"jit":"on","max_parallel_workers_per_gather":"0"}`；完成 |
| q5_r90/runs/original_one_worker | 3 | 2261.044 | `{}`；完成 |
| q5_r90/runs/original_simple_jit | 3 | 1604.377 | `{"jit":"on"}`；完成 |
| q5_r90/runs/parallel_dedup_narrow | 3 | 3717.721 | `{"max_parallel_workers_per_gather":"1","jit":"on"}`；完成 |
| q5_r90/runs/parallel_deferred_reuse_index | 1 | 3935.563 | `{"jit":"on"}`；完成 |
| q5_r90/runs/parallel_deferred_workers1_nojit | 3 | 8493.316 | `{}`；完成 |
| q5_r90/runs/r2_batch512_dual_array | 1 | — | `{"jit":"off","statement_timeout":"45000"}`；尚未完成/失败，详见原始记录 |
| q5_r90/runs/r2_batch512_hash_supplier | 1 | 15171.369 | `{"jit":"off","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_best_baseline | 3 | 3178.744 | `{}`；完成 |
| q5_r90/runs/r2_exists_orders | 1 | 11688.217 | `{"statement_timeout":"45000","jit":"off"}`；完成 |
| q5_r90/runs/r2_exists_orders_hashed | 1 | 7164.235 | `{"statement_timeout":"45000","jit":"off"}`；完成 |
| q5_r90/runs/r2_exists_prefiltered | 1 | 10685.036 | `{"jit":"off","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_group_nationkey | 1 | 12874.409 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_include90 | 3 | 11915.360 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_narrow_costs | 1 | 10093.067 | `{"parallel_setup_cost":"0","parallel_tuple_cost":"0","random_page_cost":"1.1","effective_io_concurrency":"200","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_narrow_jitoff | 1 | 13529.995 | `{"jit":"off","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_narrow_recheck | 1 | 8552.347 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_narrow_workers2 | 1 | 12732.752 | `{"max_parallel_workers_per_gather":"2","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_supplier_inline | 1 | 13390.031 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_supplier_push | 1 | 5762.218 | `{"jit":"off","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_zero_bounds1 | 1 | 35743.072 | `{"max_parallel_workers_per_gather":"1","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r2_zero_sorted1 | 1 | — | `{"max_parallel_workers_per_gather":"1","statement_timeout":"45000"}`；尚未完成/失败，详见原始记录 |
| q5_r90/runs/r3_best_end | 1 | 8641.784 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_best_start | 1 | 5121.191 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_distinct_confirm | 3 | 16137.926 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_double_confirm1 | 3 | 4168.365 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_double_distinct_lines | 3 | 11926.718 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_double_initarray | 1 | 9383.867 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_double_jiton | 3 | 8391.024 | `{"jit":"on","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_double_workers2 | 3 | 3446.141 | `{"max_parallel_workers_per_gather":"2","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_barrier | 1 | 17306.904 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_distinct | 1 | 4218.021 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_explicit_collapse1 | 1 | 14806.572 | `{"join_collapse_limit":"1","from_collapse_limit":"1","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_group | 1 | 6978.082 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_initarray | 3 | 12581.139 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_semibarrier | 1 | 3765.015 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r3_supplier_semifilter | 1 | 6136.708 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_baseline_end | 3 | 2668.171 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_baseline_start | 3 | 5814.955 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_buffers1024 | 3 | 8192.611 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_buffers128 | 3 | 3379.251 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_buffers256 | 3 | 2658.290 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_buffers512 | 3 | 4484.933 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_buffers768 | 3 | 3302.137 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_build256_workers1 | 3 | 9364.942 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_build512_workers1 | 3 | 7168.572 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_build512_workers2 | 3 | 6948.409 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_fixedpoint_guarded | 3 | 5960.548 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_fixedpoint_split | 3 | 7130.350 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r4_private_hash | 3 | 1841.117 | `{"enable_parallel_hash":"off","statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r7_exact_line | 2 | 2473.065 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/r7_exact_line_pk | 2 | 5147.833 | `{"statement_timeout":"45000"}`；完成 |
| q5_r90/runs/supplier_arrays_screen | 1 | 31927.192 | `{}`；完成 |
| q5_r90/runs/supplier_first_jit_screen | 1 | 3787.256 | `{}`；完成 |
| q5_r90/runs/supplier_first_nojit_screen | 1 | 3711.388 | `{"jit":"off"}`；完成 |

## 当前本机状态与复现位置

- 第二轮实验期间本机索引与参数会变化，当前状态以 `round2/PROGRESS.md` 和 `LATEST_BEST.json` 为准；第六轮最佳复现文件完整保留。
- 第六轮当前参数：`parallel_dedup.conf`；统计默认采样 100，未创建扩展统计对象。
- 正式最佳完整提交：`parallel_dedup_manifest.yaml`；对应 81.87；这是第二轮开始前的已验证最佳。81.23、80.43 历史版本分别保存在 `parallel_deferred_manifest.yaml`、`candidate_jit_manifest.yaml`。
- 第三次正式提交：`narrow_bounds_manifest.yaml`、`official_submission_3.json`、`official_result_3_raw.json`。
- 历史第四轮：`candidate_parallel_deferred.sql`、`parallel_deferred.conf`、`parallel_deferred_manifest.yaml`、`official_result_4_raw.json`。第五轮已测 `candidate_order_bounds.sql` + `cover_bounds_parallel2.conf`。
- Q17 官方 91.91 及 `../q17/` 复现材料保留；Q21/Q9 尚未开展。
- 第五轮已核对 Decimal 结果一致并提交，任务 `judge_RR6z6guIqesSSEHu`；80.51 分，完整结果见 `official_result_5_raw.json`。
- 历史第六轮最佳 `candidate_parallel_dedup.sql`：先并行取价格，随后按每条明细的主键去掉自连接带来的重复，尝试在不增加行号索引体积的情况下保留并行读取。第六轮已完成三次后续本地测量、精确 Decimal 核对、本地规则校验和正式评测。正式 81.87 分，刷新最佳；热运行 2.101337 秒，索引 104.367913 秒，统计 0 秒，有效 2.623176565 秒。任务 judge_lt_5EsoiFYdcWBzd。
- 暂停时结论：当前没有经验证、预计足以直接越过 90 的新方案。主要问题是约 45.7 万次订单索引查找、约 7.3 万条合格明细取数，以及索引建设摊销之间的取舍。
- 达到 90 还需降低有效耗时约 0.511617 秒；若保持第六轮索引成本，热运行必须从 2.101337 秒降至 1.589720 秒（约 24.3%）。
- 此前暂停后，用户已授权第二轮资料研究与实测，见 [第二轮进度](round2/PROGRESS.md)。


## 2026-12-09 新思路复核与后续实验

用户提供的五项思路、原始 Q5 执行计划和两张 PEV2 截图已逐项复核，并查阅 PostgreSQL 17 官方文档。详见 [思路复核与资料](IDEA_REVIEW_CN.md)。

主要修正：订单号局部索引已经采用；最终最佳自连接只有 4 条多余输出，未发生严重重复放大；最终 SQL 的本地 JIT 汇总约 27–42 ms；PG17 effective_io_concurrency 仅影响位图堆扫描。值得新测的是订单级 EXISTS、单独改变 fillfactor，以及有序小批次键值查找。上述为初始分析；随后已获授权实测，结果见 round2/PROGRESS.md，不能将初始设想当作实测收益。


## 第五轮：用户指定64/32MiB直接提交

[第五轮正式结果](round5/REPORT_CN.md)，三份清单已核对只有shared_buffers不同。


## 第四轮：ICS方向实际验证

[第四轮进度](round4/PROGRESS.md)，精确定点计算、私有哈希、缓存分配与固定索引建设对照。


## 第三轮：修正公开方案继续优化

[第三轮完整报告](round3/REPORT_CN.md)。第9–12轮分别84.26/84.82/86.17/87.59；原始过程见round3/PROGRESS.md，最佳入口LATEST_BEST.json。


## 第二轮详细报告

[课件、公开方法与全部实测](round2/REPORT_CN.md)。当前最佳 SQL/配置/清单与状态均见 [LATEST_BEST.json](LATEST_BEST.json)。


## 第六轮：缓存邻域、最终瓶颈与系统资料

[第六轮结果](round6/REPORT_CN.md)；[B-tree、课件、CSAPP与论文](round6/SYSTEM_RESEARCH_CN.md)。本轮16/24/48MiB直接正式对照，32MiB三次最新诊断，以及排序/哈希聚合筛选；状态见round6/PROGRESS.md。


## 第七轮：提前去重与局部性/并行的取舍

[第七轮报告](round7/REPORT_CN.md)。首两阶段30次本地计时、15次真实金额检查，另加行号覆盖索引复测；21项只读语义边界检查及6个官方候选；三种提前去重改写与原SQL工作内存8MiB组合，过程见round7/PROGRESS.md。
