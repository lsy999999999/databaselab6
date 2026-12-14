import pathlib,json,datetime
ROOT=pathlib.Path(__file__).resolve().parent;best=json.loads((ROOT/'LATEST_BEST.json').read_text())
lines=['# Q17结合数据与计算机系统的重新调优','',
'用户要求先确认Q5全部记录，再用同样的ICS和实际数据方法重新做第二题。Q5编号1–27轮回执已核对终结，早期版本和所有已保存文件生成清单，见../q5_r90/ARTIFACT_INVENTORY_CN.md。原Q17官方91.91文件保留于../q17/；本轮独立保存，不覆盖。','',
'## 查询与原始最佳','',
'对Brand#23、MED BOX零件，找到数量低于该零件全部明细平均数量20%的明细，收入总和除7。均值必须包含该零件全部明细，不能先过滤低数量再计算均值。原最佳用窗口AVG，复用课程明细零件号索引，仅建64KiB零件局部索引，热83.247ms、建设0.872904s、有效87.61152ms，官方91.91。','',
'## 数据与系统诊断','',
'实际2044个目标零件、61385条明细，分散在59749个堆页（按8KiB约466.789MiB），此外还有索引/可见性等页。每零件13–50行，平均30.032；数量观测1–50且无小数/NaN。这些是当前数据观察，不把它们硬编码为所有合法输入的保证。','',
'恢复原1GiB/32MiB配置及64KiB零件索引，移除本机Q5学生索引而保留所有课程内置索引。原Q5官方92.67及复现文件保持，本机现在用于Q17。','',
'基线诊断4次224.966/81.084/82.981/92.349ms，均67526个PG命中块、0读块，容器块读取增量0、临时I/O0。CPU计数包括容器后台、psql与测量开销，不能把约80ms查询外的容器CPU全部记为查询热点。该热工作集由PG缓冲容纳，与Q5大量PG缓存外读取由OS缓存供给的情况不同；不能照搬16MiB缓存。','',
'## 对应的ICS思路','',
'- 容量与工作集：实测所需页数量，围绕512/768/1024MiB看容量未命中，而非假定小缓存总快。',
'- 时间局部性/分块：每个零件只约30行，在本地小窗口/数组中计算并筛选，尝试减少全局分区处理。',
'- 数据搬运与启动成本：动态零件数组让一次明细Index Scan处理所有目标键；位图堆访问另测物理页顺序收益。',
'- 并行成本：比较两核读取与Gather Merge；逐零件LATERAL计划常把Gather放在小part扫描上，真正的明细/聚合仍在主进程，不能声称用了双核重计算。',
'- 物化和表示：紧凑中间集可重复扫描，但数组/记录构造、物化与哈希也有成本；SQL数组不等于执行器SIMD。',
'- 建设摊销：原查询仅约80ms，新建全明细覆盖索引的建设摊销很容易超过整个查询成本，因此复用内置索引为主。','',
'并行门槛两个参数在课程界面明确列为允许内存项。裸0写法被接口以无效/不安全值拒绝；改为合法8kB单位通过，所有参数通过课程接口正常应用并核对实际值，没有绕过限制。仅出现允许的Gather并不保证更快。','',
'低阈值基础JIT作为CPU方向的规则检查：jit_above_cost被课程接口拒绝，保存jit_policy.json，不作为正式候选；没有把未运行的JIT当作性能实验。', '',
'## SQL与参数实测','']
for title,path in [('原串行配置SQL比较','screen/summary.json'),('允许的并行配置SQL比较','parallel_screen/summary.json'),('动态批次与位图访问','batch_screen/summary.json'),('缓存容量对照','cache_trials/summary.json')]:
 p=ROOT/path
 if not p.exists():continue
 lines+=['### '+title,'','| 方案 | 首次(ms) | 后续中位(ms) | 精确金额 |','|---|---:|---:|---|']
 for d in json.loads(p.read_text()):
  first=d.get('runs',[{}])[0].get('execution_ms',0)
  lines.append(f"| {d['name']} | {first:.3f} | {d.get('warm_median_ms',0):.3f} | {d.get('exact_decimal',False)} |")
 lines+=['']
lines+=['各组首次单列、后续3次中位；并非严格清OS缓存后的冷启动。本地缓存、调度和桌面负载会漂移，必须以官方回执判断提分。未生成有效并行Append的分支只保存计划，不能当作真正并行优化。aggregate_filtered原连接计划会扫整张lineitem，因此保存计划后未执行；改为逐键LATERAL后才实测。','',
'只读小数据覆盖重复明细、等于阈值时严格小于、空零件/空结果、负零件号、NaN数量/金额。所有入选正式SQL还要通过真实Decimal金额、课程规则、签名清单和官方正确性检查。','',
'## 官方结果','',
'| 轮次 | 方案 | 节点 | 热中位(ms) | 建设(s) | 有效(ms) | 分数 |','|---|---|---|---:|---:|---:|---:|']
old=json.loads((ROOT.parent/'q17/official_result_raw.json').read_text());allrows=[('1','原始窗口最佳',old)]
reg=json.loads((ROOT/'candidates.json').read_text()) if (ROOT/'candidates.json').exists() else {}
for n,item in reg.items():
 p=ROOT/f'official_result_{n}_raw.json'
 if p.exists():
  d=json.loads(p.read_text());assert d['task_id']==json.loads((ROOT/f'official_submission_{n}.json').read_text())['task']['task_id'];allrows.append((n,item['name'],d))
 else:lines.append(f"| {n} | {item['name']} | 待完成 | — | — | — | — |")
for n,name,d in allrows:
 r=d.get('result',{});v=r.get('timing',{});lines.append(f"| {n} | {name} | {r.get('node_id','—')} | {v.get('tuned_seconds',0)*1000:.3f} | {v.get('index_build_seconds',0):.6f} | {v.get('effective_seconds',0)*1000:.6f} | {r.get('query_score','—')} |")
lines+=['','提交均由当时本机真实catalog生成清单，服务器validate后原样submit-query，核对接受文本一致。按平台间隔串行提交，任务ID逐一对应，无重复提交。不同节点/时间仍影响小幅分差。','',
'## 结论与完成量','', '本轮共112次本地EXPLAIN ANALYZE（4次诊断、原串行SQL32次、并行配置32次、批次/位图24次、缓存20次），另有逐组真实Decimal检查；10个SQL版本×4类数据共40项独立边界核验，5次新官方评测全部正确。最高91.91→92.50，热83.247→80.933ms，有效87.611520→85.236920ms。提升较小，跨节点差异保留，不将全部分差归于缓存。', '', '最佳保留原窗口SQL和小索引，512MiB容纳工作集；256MiB会反复从PG缓存外读取约6.2万页。分块/批次/并行/物化/位图等尝试未超最高，未新建大明细索引。原Q17旧版本与Q5全部材料保留；共享本机容器当前用于Q17最高分方案。', '',
'## 当前最佳与复现','',f"最高官方**{best['official_score']}**；热中位{best['timing']['tuned_seconds']*1000:.3f}ms，有效{best['timing']['effective_seconds']*1000:.6f}ms。状态：{best['status']}。",'',
'最佳SQL：'+best['files']['sql']+'；配置：'+best['files']['config']+'；官方回执：'+best['files']['official_receipt']+'。','',
'实验过程见WORK_LOG_CN.md；最新最高入口LATEST_BEST.json。最终同步和当下本机目录核验均已完成，见FINAL_CHECKS.json；所有5次新官方任务已结束。','']
(ROOT/'REPORT_CN.md').write_text('\n'.join(lines));print('Q17 report updated')
