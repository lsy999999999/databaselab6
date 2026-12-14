"""Regenerate the reviewable Q5 experiment log from saved measurements and official receipts."""
import datetime,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
best=json.loads((ROOT/'LATEST_BEST.json').read_text())
timing=best['timing']
lines=['# Q1（TPC-H Q5）调优实验记录','',f'最后更新：{now:%Y-%m-%d %H:%M:%S}（北京时间）。','',
'## 当前结果与目标','',
f"- 状态：**当前正式最佳 {best['official_score']}；当前阶段及本机状态见LATEST_BEST.json；第七轮提前去重/访问顺序/工作内存对照见round7/REPORT_CN.md。**"
,f"- 用户目标：正式评分至少90；{'已达到，用户已授权继续优化。' if best['target_reached'] else '尚未达到。'}",
f"- 已确认正式最高分：**{best['official_score']}**，见 `{best['files']['official_receipt']}`。旧 `../q5/` 的 78.48 为历史版本。",
f"- 90阈值：**有效耗时≤2.111560秒**。当前最佳 {timing['effective_seconds']:.6f} 秒，{'已达到' if best['target_reached'] else '尚未达到'}。",
'- 有效耗时 = 5 次热运行的中位数 +（索引建设秒数 + 统计分析秒数）/ 200。',
'- 2 vCPU、4 GiB 内存、512 MiB共享内存；保持原题全部语义，不硬编码结果或中间数据。','',
'## 正式评测记录','',
'| 记录 | 主要变化 | 热运行中位数(s) | 建索引(s) | 统计(s) | 有效耗时(s) | 得分 |','|---|---|---:|---:|---:|---:|---:|']
old=ROOT.parent/'q5'/'official_final_result.json'
for p in ([old] if old.exists() else [])+sorted(ROOT.glob('official_result_*_raw.json'),key=lambda p:int(p.name.split('_')[2])):
 d=json.loads(p.read_text());t=d.get('task',d);r=t.get('result',t);v=r.get('timing',{})
 if not v:continue
 desc={'official_result_1_raw.json':'窄订单/供应商索引，最后取价格，高采样统计','official_result_2_raw.json':'原 SQL，订单覆盖索引，JIT，高采样统计','official_result_3_raw.json':'窄索引，等价边界，按序取价格，无额外统计','official_result_4_raw.json':'行号精确定位，复用窄索引并行取价格','official_result_5_raw.json':'覆盖索引，免额外统计，2 个并行工作进程','official_result_6_raw.json':'窄索引，并行取价格后按明细主键去重','official_result_7_raw.json':'窄索引，先按国家编号汇总后取名称','official_result_8_raw.json':'第7轮相同SQL和索引，关闭JIT','official_result_9_raw.json':'修复公开方案同国条件，小供应商哈希并行','official_result_10_raw.json':'动态国家数组预筛供应商，共享并行哈希','official_result_11_raw.json':'客户/供应商双侧动态国家筛选，并行2','official_result_12_raw.json':'双侧动态国家筛选，并行1对照','official_result_13_raw.json':'当前SQL私有哈希，对照未胜','official_result_14_raw.json':'768MiB缓存分配正式对照','official_result_15_raw.json':'128MiB缓存正式对照','official_result_16_raw.json':'128MiB缓存+256MiB建设内存/global1，正式90.16','official_result_17_raw.json':'64MiB缓存直接正式对照','official_result_18_raw.json':'32MiB缓存直接正式对照','official_result_19_raw.json':'16MiB缓存直接正式对照','official_result_20_raw.json':'24MiB缓存直接正式对照','official_result_21_raw.json':'48MiB缓存直接正式对照','official_result_22_raw.json':'提前去重键、直接按国家名汇总','official_result_23_raw.json':'提前去重键、国家编号先汇总','official_result_24_raw.json':'提前去重键、按订单号顺序取价格','official_result_25_raw.json':'原最佳SQL、工作内存8MiB组合','official_result_26_raw.json':'新底座行号覆盖索引、即时精确取价格','official_result_27_raw.json':'行号覆盖索引、内置PK与并行部分聚合'}.get(p.name,'历史组合方案')
 lines.append(f"| {p.name} | {desc} | {v.get('tuned_seconds',0):.6f} | {v.get('index_build_seconds',0):.3f} | {v.get('statistics_build_seconds',0):.3f} | {v.get('effective_seconds',0):.6f} | {r.get('query_score',r.get('official_score','待核'))} |")
lines+=['','## 已验证的变化与结论','',
'1. 订单号优先覆盖索引：避免对约 183 万条候选明细取价格时逐行读取数据表，曾得到正式 80.43 分。索引建设约 136 秒，加统计约 33 秒，摊销约 0.848 秒。',
'2. 较小的 `(l_orderkey,l_suppkey)` 索引：先找约 7.3 万个合格订单/供应商对，再取价格。必须去重合格对；最后仍返回该对的每一条明细，避免重复供应商的订单被错误放大。结果已逐国家及 Decimal 金额核对。',
'3. 供应商号优先：约 20,037 次范围查找，比订单优先约 456,771 次查找更少，但扫描约 1,202 万索引键；本地约 3.7 秒，未胜出，已删除该索引。',
'4. 免高采样统计：在订单号相等条件外增加其蕴含的上下界，不改变语义，却能在默认统计下得到并行索引计划。第三次正式评测统计成本为 0，确认有效；但查询仍需 2.237 秒，80.11 分，未超最高分。',
'5. 串行取价格：物化合格对会使最后约 7.3 万条价格读取串行。已增加明细行号，用唯一的订单号/行号精确定位每一行，移除物化与 DISTINCT，使价格读取也并行。已精确核对结果，第四次正式 81.23 分，刷新最佳。热运行 2.071665 秒，索引 119.553865 秒，统计成本 0。',
'6. 缓存/建索引内存：接口明确拒绝 `shared_buffers=2GB` 和 `maintenance_work_mem=1GB`；未绕过接口。这些是历史上限检查；当前实际配置以LATEST_BEST.json指向的配置与最终核验为准。',
'7. 本地测量波动：同计划近期耗时大幅波动；观测到桌面和其他应用负载较高，未关闭用户应用。所有原始测量保留，最终是否提分以云端官方回执为准。'
,'8. 不同正式候选分配到不同评测节点，分差包含节点差异；不能把跨节点结果当成严格单变量实验。','',
'## 提交和复现注意事项','',
'每次由本机真实目录快照生成提交清单，再校验并原样提交；提交后核对服务端接受的 manifest_text 完全相同。不要使用会生成旧快照的 submit-current-query。所有候选的 SQL、配置、清单、等价性记录和正式回执分别保留，不覆盖历史。','',
'## 本地实验完整索引','',
'每轮目录 `runs/<实验名>/` 保存查询、环境、参数、首次执行、后续执行的完整计划及测量摘要。首次执行不参与后续运行中位数。筛选实验只有 1 次后续运行，不能当成稳定性结论。','',
'| 实验 | 后续运行次数 | 后续中位数(ms) | 设置 / 状态 |','|---|---:|---:|---|']
for folder in [ROOT.parent/'q5',ROOT]:
 for p in sorted((folder/'runs').glob('*/metadata.json')):
  d=json.loads(p.read_text());v=d.get('warm_median_ms')
  settings=json.dumps(d.get('settings',{}),ensure_ascii=False,separators=(',',':'))
  state='完成' if v is not None else '尚未完成/失败，详见原始记录'
  lines.append(f"| {folder.name}/runs/{p.parent.name} | {d.get('repeats','?')} | {v:.3f} | `{settings}`；{state} |" if v is not None else f"| {folder.name}/runs/{p.parent.name} | {d.get('repeats','?')} | — | `{settings}`；{state} |")
lines+=['','## 当前本机状态与复现位置','',
'- 第二轮实验期间本机索引与参数会变化，当前状态以 `round2/PROGRESS.md` 和 `LATEST_BEST.json` 为准；第六轮最佳复现文件完整保留。',
'- 第六轮当前参数：`parallel_dedup.conf`；统计默认采样 100，未创建扩展统计对象。',
'- 正式最佳完整提交：`parallel_dedup_manifest.yaml`；对应 81.87；这是第二轮开始前的已验证最佳。81.23、80.43 历史版本分别保存在 `parallel_deferred_manifest.yaml`、`candidate_jit_manifest.yaml`。',
'- 第三次正式提交：`narrow_bounds_manifest.yaml`、`official_submission_3.json`、`official_result_3_raw.json`。',
'- 历史第四轮：`candidate_parallel_deferred.sql`、`parallel_deferred.conf`、`parallel_deferred_manifest.yaml`、`official_result_4_raw.json`。第五轮已测 `candidate_order_bounds.sql` + `cover_bounds_parallel2.conf`。',
'- Q17 官方 91.91 及 `../q17/` 复现材料保留；Q21/Q9 尚未开展。',
'- 第五轮已核对 Decimal 结果一致并提交，任务 `judge_RR6z6guIqesSSEHu`；80.51 分，完整结果见 `official_result_5_raw.json`。'
,'- 历史第六轮最佳 `candidate_parallel_dedup.sql`：先并行取价格，随后按每条明细的主键去掉自连接带来的重复，尝试在不增加行号索引体积的情况下保留并行读取。第六轮已完成三次后续本地测量、精确 Decimal 核对、本地规则校验和正式评测。正式 81.87 分，刷新最佳；热运行 2.101337 秒，索引 104.367913 秒，统计 0 秒，有效 2.623176565 秒。任务 judge_lt_5EsoiFYdcWBzd。'
,'- 暂停时结论：当前没有经验证、预计足以直接越过 90 的新方案。主要问题是约 45.7 万次订单索引查找、约 7.3 万条合格明细取数，以及索引建设摊销之间的取舍。'
,'- 达到 90 还需降低有效耗时约 0.511617 秒；若保持第六轮索引成本，热运行必须从 2.101337 秒降至 1.589720 秒（约 24.3%）。'
,'- 此前暂停后，用户已授权第二轮资料研究与实测，见 [第二轮进度](round2/PROGRESS.md)。','']
lines += ['', '## 2026-12-09 新思路复核与后续实验', '', '用户提供的五项思路、原始 Q5 执行计划和两张 PEV2 截图已逐项复核，并查阅 PostgreSQL 17 官方文档。详见 [思路复核与资料](IDEA_REVIEW_CN.md)。', '', '主要修正：订单号局部索引已经采用；最终最佳自连接只有 4 条多余输出，未发生严重重复放大；最终 SQL 的本地 JIT 汇总约 27–42 ms；PG17 effective_io_concurrency 仅影响位图堆扫描。值得新测的是订单级 EXISTS、单独改变 fillfactor，以及有序小批次键值查找。上述为初始分析；随后已获授权实测，结果见 round2/PROGRESS.md，不能将初始设想当作实测收益。', '']
lines += ['', '## 第五轮：用户指定64/32MiB直接提交', '', '[第五轮正式结果](round5/REPORT_CN.md)，三份清单已核对只有shared_buffers不同。', '']
lines += ['', '## 第四轮：ICS方向实际验证', '', '[第四轮进度](round4/PROGRESS.md)，精确定点计算、私有哈希、缓存分配与固定索引建设对照。', '']
lines += ['', '## 第三轮：修正公开方案继续优化', '', '[第三轮完整报告](round3/REPORT_CN.md)。第9–12轮分别84.26/84.82/86.17/87.59；原始过程见round3/PROGRESS.md，最佳入口LATEST_BEST.json。', '']
lines += ['', '## 第二轮详细报告', '', '[课件、公开方法与全部实测](round2/REPORT_CN.md)。当前最佳 SQL/配置/清单与状态均见 [LATEST_BEST.json](LATEST_BEST.json)。', '']
lines += ['', '## 第六轮：缓存邻域、最终瓶颈与系统资料', '', '[第六轮结果](round6/REPORT_CN.md)；[B-tree、课件、CSAPP与论文](round6/SYSTEM_RESEARCH_CN.md)。本轮16/24/48MiB直接正式对照，32MiB三次最新诊断，以及排序/哈希聚合筛选；状态见round6/PROGRESS.md。', '']
lines += ['', '## 第七轮：提前去重与局部性/并行的取舍', '', '[第七轮报告](round7/REPORT_CN.md)。首两阶段30次本地计时、15次真实金额检查，另加行号覆盖索引复测；21项只读语义边界检查及6个官方候选；三种提前去重改写与原SQL工作内存8MiB组合，过程见round7/PROGRESS.md。', '']
(ROOT/'WORK_LOG_CN.md').write_text('\n'.join(lines))
print(str(ROOT/'WORK_LOG_CN.md'))
