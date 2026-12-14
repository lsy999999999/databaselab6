import pathlib,json,datetime
root=pathlib.Path(__file__).resolve().parents[1];best=json.loads((root/'LATEST_BEST.json').read_text())
lines=['# Q5第三轮：修正公开方案后继续优化','',f"当前正式最佳：**{best['official_score']}**。目标90，是否达成：{best['target_reached']}。",'',
'## 对用户建议的回应','',
'公开示例漏掉同国条件，可以补回来再用；不应因示例存在语义缺陷而放弃其筛选下推和连接顺序思路。本轮以83.49为起点，修复条件后继续测量。文章：[Database Doctor — TPC-H Q5](https://database-doctor.com/posts/tpch-q05)。','',
'所有候选均保留 `supplier.s_nationkey=customer.c_nationkey`，亚洲国家集合从 nation/region 动态读取，不硬编码国家号、供应商号或答案。正式候选逐国家及Decimal金额与课程基准精确比较。','',
'## 这次真正改变了什么','',
'| 方法 | 计划变化与判断 |','|---|---|',
'| 供应商子查询加OFFSET0 | 小哈希成功，但Gather在供应商连接之前，过滤与价格读取串行 |',
'| 冗余IN半连接 | 地区筛选被推迟到末端，没有减少供应商哈希 |',
'| 供应商DISTINCT/GROUP BY | 建立约2万行供应商哈希，价格读取保留在Gather下；DISTINCT版第9轮正式84.26 |',
'| 动态国家数组 | InitPlan只执行小国家查询一次；在Parallel Seq Scan supplier直接过滤，免去DISTINCT，使用共享并行哈希 |',
'| 客户与供应商双侧数组 | 客户侧也能并行索引只读扫描，并共享客户哈希；避免每个进程重复构建客户集合 |',
'| 显式连接顺序 | 会得到小并行供应商哈希，但课程接口不允许join_collapse_limit/from_collapse_limit，没有绕过 |',
'| 国家奇偶互斥分支 | 估计计划为顺序Append，未得到期望的两支完整并行；保存计划后未运行 |','',
'最后检查JIT：新查询132个函数、触发完整优化，本地汇总编译0.629–1.062秒，含多进程重叠，不等于串行墙钟。未见足够收益依据，保持JIT off，未新增正式JIT提交。', '', '同国条件补回后，不能沿用文章遗漏条件时的中间行数、速度或结果；本轮只采用自身真实测量。', '', '实际节点核验：原版本客户索引返回60054×10=600540行，双侧数组并行2返回100090×3=300270行；供应商筛选后6679×3≈20037行。客户哈希共享和供应商预筛已在实际执行中确认，详细见plan_comparison.json。','',
'## 本地测量','',
'先单次筛选，可信候选补三次后续测量。首次执行不计入后续中位数。不同实验按顺序执行，不同时在本地跑性能查询。','',
'| 实验 | 首次(ms) | 后续次数 | 后续中位数(ms) | 状态 |','|---|---:|---:|---:|---|']
for p in sorted((root/'runs').glob('r3_*/metadata.json')):
 d=json.loads(p.read_text());runs=d['runs'];first=runs[0].get('execution_ms') if runs else None;warm=[r['execution_ms'] for r in runs[1:] if 'execution_ms' in r]
 fmt=lambda v:f'{v:.3f}' if v is not None else '—'
 errors=[r['error'].replace('\n',' ') for r in runs if 'error' in r]
 lines.append(f"| {d['case']} | {fmt(first)} | {len(warm)} | {fmt(d.get('warm_median_ms'))} | {'；'.join(errors) if errors else '完成' if d.get('warm_median_ms') else '进行中'} |")
lines+=['','本机波动持续明显：同一DISTINCT版后三次10.481/16.138/18.240秒，而云端中位1.941秒；同一小数组版后三次12.581/36.593/4.234秒。因此本地主要核对实际计划，不用其绝对值推算官方得分，也不把单次快慢当参数定论。','',
'## 正式评测','',
'| 轮次 | 方法 | 节点 | 热中位(s) | 索引(s) | 有效(s) | 得分 |','|---|---|---|---:|---:|---:|---:|']
names={8:'上一轮最佳',9:'修正公开方案+DISTINCT供应商预筛',10:'供应商动态国家数组',11:'客户/供应商双侧动态数组+并行2',12:'双侧数组+并行1正式对照'}
for i in names:
 p=root/f'official_result_{i}_raw.json'
 if not p.exists():continue
 t=json.loads(p.read_text());r=t.get('result',{});v=r.get('timing',{})
 lines.append(f"| {i} | {names[i]} | {r.get('node_id','—')} | {v.get('tuned_seconds',0):.6f} | {v.get('index_build_seconds',0):.3f} | {v.get('effective_seconds',0):.6f} | {r.get('query_score','—')} |")
lines+=['',f"90分要求有效耗时≤2.111559866秒。当前最佳{best['timing']['effective_seconds']:.9f}秒，差{best['timing']['effective_seconds']-2.111559866:.9f}秒。不同节点之间的分差可能含节点差异，不能全归因于SQL或参数。",'',
'## 剩余问题与最终状态','',
'本轮将正式成绩从83.49提升到87.59，修正后的公开思路已带来实测收益；90目标仍未达到。沿用当前索引建设成本，热运行需降至≤1.594335711秒，比1.732987秒再降低约8.0%。当前主要剩余开销是45.7万次明细索引探查、约7.3万条合格明细取价格，以及约0.517秒索引建设摊销。没有验证出足够补齐缺口的新方案。', '', '本地15组实验、42次执行尝试，正式4轮（第9–12轮）；最高分本地配置、原索引与平台草稿同步，精确金额与提交清单再次通过，无未结束评测。Q17材料保持。', '', f"最佳SQL：../{best['files']['sql']}；配置：../{best['files']['config']}；提交清单：../{best['files']['manifest']}；原始回执：../{best['files']['official_receipt']}。",'',
'[逐步记录](PROGRESS.md)；[全历史](../WORK_LOG_CN.md)；[当前最佳入口](../LATEST_BEST.json)。','']
(root/'round3/REPORT_CN.md').write_text('\n'.join(lines))
