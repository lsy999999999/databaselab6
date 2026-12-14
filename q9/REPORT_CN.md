# Q9 调优记录与结果

目标：官方至少93。当前状态：completed_target_reached，最高：96.63。

性能以平台官方为准；不在本机反复测速排名。本机用于真实索引/参数准备、预估计划和小数据语义边界。平台执行计划可视化的数据源是连接器；如为诊断生成实际计划，只用于看行数/读页/回表/溢写，不代替正式分数。

## 原题与方向

对名称含green的零件，按国家和订单年份汇总收入减供应成本。保留part/supplier/lineitem/partsupp/orders/nation全部连接语义。

绿色零件局部索引→partsupp覆盖索引→lineitem复合键覆盖索引，保留两个复合连接等式；订单日期覆盖索引支持并行Hash Join。国家编号和年份先聚合，最后关联名称并再次按名称/年份汇总，保留同名国家语义。首版即96.63，含全部建设摊销，已达到93目标。

## 官方提交

| 轮次 | 候选 | 状态/节点 | 热(s) | 建设(s) | 有效(s) | 得分 |
|---|---|---|---:|---:|---:|---:|
| 1 | q9_v1_cover_late_nation | succeeded/judge-class3 | 6.983032 | 166.527 | 7.815668 | 96.63 |

所有清单由当时本机实际目录生成、服务器验证后原样提交，逐任务核对ID和接受文本；失败/规则拒绝保留。建设按200次摊销。不同节点与缓存初态可能影响差异，不能把微小分差全部归因某个参数。

## 正确性、诊断与来源

已保存6项独立小数据边界等价检查；全数据正确性由官方参考结果独立比对。

首轮连接器诊断：3261612条明细，435128次明细索引探测；所有覆盖扫描Heap Fetches=0，共享哈希1批/272448KiB，temp读写0。PG累计读185429块，不能直接当物理SSD读取。诊断来自local-runner，时长不作云端成绩。

未提交候选：不建明细覆盖索引会大量随机回表；early_partsupp物化主连接串行且将约326万行估为80；part_probes仍由供应组合驱动明细；array_lines将约326万行估为337行，串行逐行查partsupp/orders/supplier。两种真正128MB工作内存配置只准备未提交。

首轮配置原文件work128.conf名称有误，实际内容和签名清单均为work_mem64MB。准确命名副本round1_cache512_work64.conf与其字节一致；原文件/签名清单保留。最终shared_buffers512MB、work_mem64MB、worker1、JIT off。

公开资料及迁移判断见../remaining/README_CN.md；系统层面因果链见../remaining/PLAN_GUIDE_CN.md，原文在../remaining/research/。目标预算见../remaining/score_targets.json。原始SQL为original.sql，逐步过程WORK_LOG_CN.md；每个正式候选的SQL/配置/目录/服务器清单/接受回执/最终回执分别保留。

## 最佳版本

```json
{
  "query_id": "tpch_q9",
  "official_score": 96.63,
  "target_score": 93,
  "status": "completed_target_reached",
  "files": {
    "sql": "late_nation.sql",
    "config": "round1_cache512_work64.conf",
    "manifest": "q9_v1_cover_late_nation_manifest.yaml",
    "official_receipt": "official_result_1_raw.json",
    "catalog": "q9_v1_cover_late_nation_catalog.json"
  },
  "task_id": "judge_4zzYuxuOwTTp5tsQ",
  "timing": {
    "amortized_setup_seconds": 0.8326359750000001,
    "baseline_seconds": 81.31941499999999,
    "effective_seconds": 7.815667975,
    "effective_speedup": 10.404666019605315,
    "index_build_seconds": 166.527195,
    "measured_runs_ms": [
      6992.024,
      6983.032,
      6983.509,
      6888.741,
      6909.759
    ],
    "raw_speedup": 11.645287462523441,
    "setup_amortization_runs": 200,
    "setup_seconds": 166.527195,
    "speedup": 11.645287462523441,
    "statistics_build_seconds": 0.0,
    "tuned_seconds": 6.983032,
    "warmup_ms": 16668.055
  },
  "local_state": "Current local indexes/config and signed platform draft match best accepted official candidate. Correctness confirmed by official reference comparison; no local performance ranking. No pending task for this query."
}
```
