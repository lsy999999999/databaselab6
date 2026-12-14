import pathlib,json,math,datetime
LAB=pathlib.Path(__file__).resolve().parent.parent
for tag in ['q21','q9']:
 R=LAB/tag;best=json.loads((R/'LATEST_BEST.json').read_text());reg=json.loads((R/'candidates.json').read_text()) if (R/'candidates.json').exists() else {};lines=['# '+tag.upper()+' 调优记录与结果','',f'目标：官方至少93。当前状态：{best["status"]}，最高：{best["official_score"]}。','',
'性能以平台官方为准；不在本机反复测速排名。本机用于真实索引/参数准备、预估计划和小数据语义边界。平台执行计划可视化的数据源是连接器；如为诊断生成实际计划，只用于看行数/读页/回表/溢写，不代替正式分数。','',
'## 原题与方向','']
 if tag=='q21':lines+=['统计沙特供应商在已完成订单中的迟到明细，要求同单有其他供应商，但没有其他迟到供应商。同一供应商多条迟到明细必须逐行计数；供应商同名时仍合并。','',
'首版保留原SQL，建立晚到行的(supplier,order)局部索引，订单/供应商/日期的覆盖索引以及完成订单局部索引，使三次lineitem访问尽量Index Only Scan。预估计划可按订单有序流并行Hash Join，再反连接/半连接，少回表、少读宽行。另准备供应商编号先汇总、动态供应商数组以及单次MIN/MAX订单统计改写，先验证语义与计划，按实际瓶颈选择正式候选。']
 else:lines+=['对名称含green的零件，按国家和订单年份汇总收入减供应成本。保留part/supplier/lineitem/partsupp/orders/nation全部连接语义。','',
 '绿色零件局部索引→partsupp覆盖索引→lineitem复合键覆盖索引，保留两个复合连接等式；订单日期覆盖索引支持并行Hash Join。国家编号和年份先聚合，最后关联名称并再次按名称/年份汇总，保留同名国家语义。首版即96.63，含全部建设摊销，已达到93目标。']
 lines+=['','## 官方提交','', '| 轮次 | 候选 | 状态/节点 | 热(s) | 建设(s) | 有效(s) | 得分 |','|---|---|---|---:|---:|---:|---:|']
 for n,it in reg.items():
  p=R/f'official_result_{n}_raw.json'
  if not p.exists():lines.append(f'| {n} | {it["name"]} | 未完成 | — | — | — | — |');continue
  t=json.loads(p.read_text());r=t.get('result',{});v=r.get('timing',{});lines.append(f'| {n} | {it["name"]} | {t["status"]}/{r.get("node_id","—")} | {v.get("tuned_seconds",0):.6f} | {v.get("setup_seconds",0):.3f} | {v.get("effective_seconds",0):.6f} | {r.get("query_score","—")} |')
 lines+=['','所有清单由当时本机实际目录生成、服务器验证后原样提交，逐任务核对ID和接受文本；失败/规则拒绝保留。建设按200次摊销。不同节点与缓存初态可能影响差异，不能把微小分差全部归因某个参数。','',
'## 正确性、诊断与来源','']
 p=R/('boundary_checks_v2.json' if tag=='q21' else 'boundary_checks.json')
 if p.exists():lines.append(f'已保存{len(json.loads(p.read_text()))}项独立小数据边界等价检查；全数据正确性由官方参考结果独立比对。')
 if tag=='q21':
  lines+=['','首轮连接器实际诊断显示：734523次反连接探测后剩66378行，随后半连接留下39448条明细；所有明细/订单覆盖扫描Heap Fetches=0、无temp I/O。反连接PG读220982块，后续半连接读0，存在即时页复用。完整计划v1_diagnostic_platform.json，摘要v1_diagnostic_findings.json。',
  '', '第2轮到第3轮只改shared_buffers 512MB→128MB，但评测节点也从class3切到class2；记录显示热时延下降，不能据此把全部收益归因缓存。第1/2轮得分差还明显受建设时间影响。',
  '', '未提交候选：supplier_counts动态数组与lateral_stats单次MIN/MAX改写已通过小数据边界，但预估计划变串行，未声称更快。cache32.conf仅准备，因第3轮已达标未提交。当前共享本机已转Q9，Q21最高分复现文件/平台历史成绩完整保留；FINAL_*是完成Q21时的检查快照。']
 else:
  lines+=['','首轮连接器诊断：3261612条明细，435128次明细索引探测；所有覆盖扫描Heap Fetches=0，共享哈希1批/272448KiB，temp读写0。PG累计读185429块，不能直接当物理SSD读取。诊断来自local-runner，时长不作云端成绩。',
  '', '未提交候选：不建明细覆盖索引会大量随机回表；early_partsupp物化主连接串行且将约326万行估为80；part_probes仍由供应组合驱动明细；array_lines将约326万行估为337行，串行逐行查partsupp/orders/supplier。两种真正128MB工作内存配置只准备未提交。',
  '', '首轮配置原文件work128.conf名称有误，实际内容和签名清单均为work_mem64MB。准确命名副本round1_cache512_work64.conf与其字节一致；原文件/签名清单保留。最终shared_buffers512MB、work_mem64MB、worker1、JIT off。']
 lines+=['','公开资料及迁移判断见../remaining/README_CN.md；系统层面因果链见../remaining/PLAN_GUIDE_CN.md，原文在../remaining/research/。目标预算见../remaining/score_targets.json。原始SQL为original.sql，逐步过程WORK_LOG_CN.md；每个正式候选的SQL/配置/目录/服务器清单/接受回执/最终回执分别保留。','',
'## 最佳版本','']
 if best['official_score'] is not None:
  lines += ['```json',json.dumps(best,ensure_ascii=False,indent=2),'```']
 else:lines.append('尚无完成的官方结果，不能声称达到93。')
 (R/'REPORT_CN.md').write_text('\n'.join(lines)+'\n')
print('Q21/Q9 reports updated')
