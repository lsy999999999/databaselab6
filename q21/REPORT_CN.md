# Q21 调优记录与结果

目标：官方至少93。当前状态：completed_target_reached，最高：97.18。

性能以平台官方为准；不在本机反复测速排名。本机用于真实索引/参数准备、预估计划和小数据语义边界。平台执行计划可视化的数据源是连接器；如为诊断生成实际计划，只用于看行数/读页/回表/溢写，不代替正式分数。

## 原题与方向

统计沙特供应商在已完成订单中的迟到明细，要求同单有其他供应商，但没有其他迟到供应商。同一供应商多条迟到明细必须逐行计数；供应商同名时仍合并。

首版保留原SQL，建立晚到行的(supplier,order)局部索引，订单/供应商/日期的覆盖索引以及完成订单局部索引，使三次lineitem访问尽量Index Only Scan。预估计划可按订单有序流并行Hash Join，再反连接/半连接，少回表、少读宽行。另准备供应商编号先汇总、动态供应商数组以及单次MIN/MAX订单统计改写，先验证语义与计划，按实际瓶颈选择正式候选。

## 官方提交

| 轮次 | 候选 | 状态/节点 | 热(s) | 建设(s) | 有效(s) | 得分 |
|---|---|---|---:|---:|---:|---:|
| 1 | q21_v1_original | succeeded/judge-class2 | 3.072217 | 224.859 | 4.196512 | 91.99 |
| 2 | q21_v2_key_counts | succeeded/judge-class3 | 3.138562 | 191.787 | 4.097495 | 92.91 |
| 3 | q21_v3_cache128 | succeeded/judge-class2 | 2.719175 | 190.055 | 3.669450 | 97.18 |

所有清单由当时本机实际目录生成、服务器验证后原样提交，逐任务核对ID和接受文本；失败/规则拒绝保留。建设按200次摊销。不同节点与缓存初态可能影响差异，不能把微小分差全部归因某个参数。

## 正确性、诊断与来源

已保存9项独立小数据边界等价检查；全数据正确性由官方参考结果独立比对。

首轮连接器实际诊断显示：734523次反连接探测后剩66378行，随后半连接留下39448条明细；所有明细/订单覆盖扫描Heap Fetches=0、无temp I/O。反连接PG读220982块，后续半连接读0，存在即时页复用。完整计划v1_diagnostic_platform.json，摘要v1_diagnostic_findings.json。

第2轮到第3轮只改shared_buffers 512MB→128MB，但评测节点也从class3切到class2；记录显示热时延下降，不能据此把全部收益归因缓存。第1/2轮得分差还明显受建设时间影响。

未提交候选：supplier_counts动态数组与lateral_stats单次MIN/MAX改写已通过小数据边界，但预估计划变串行，未声称更快。cache32.conf仅准备，因第3轮已达标未提交。当前共享本机已转Q9，Q21最高分复现文件/平台历史成绩完整保留；FINAL_*是完成Q21时的检查快照。

公开资料及迁移判断见../remaining/README_CN.md；系统层面因果链见../remaining/PLAN_GUIDE_CN.md，原文在../remaining/research/。目标预算见../remaining/score_targets.json。原始SQL为original.sql，逐步过程WORK_LOG_CN.md；每个正式候选的SQL/配置/目录/服务器清单/接受回执/最终回执分别保留。

## 最佳版本

```json
{
  "query_id": "tpch_q21",
  "official_score": 97.18,
  "target_score": 93,
  "status": "completed_target_reached",
  "files": {
    "sql": "key_counts_join.sql",
    "config": "cache128.conf",
    "manifest": "q21_v3_cache128_manifest.yaml",
    "official_receipt": "official_result_3_raw.json",
    "catalog": "q21_v3_cache128_catalog.json"
  },
  "task_id": "judge_uGFNTB9-jojRHAPq",
  "timing": {
    "amortized_setup_seconds": 0.9502745450000001,
    "baseline_seconds": 153.683658,
    "effective_seconds": 3.669449545,
    "effective_speedup": 41.88193790793763,
    "index_build_seconds": 190.054909,
    "measured_runs_ms": [
      2744.722,
      2725.616,
      2719.175,
      2629.386,
      2680.182
    ],
    "raw_speedup": 56.51848740886483,
    "setup_amortization_runs": 200,
    "setup_seconds": 190.054909,
    "speedup": 56.51848740886483,
    "statistics_build_seconds": 0.0,
    "tuned_seconds": 2.719175,
    "warmup_ms": 11312.508
  },
  "local_state": "Shared local database switched to Q9. Q21 official best and saved accepted manifest/catalog are preserved for reproduction."
}
```
