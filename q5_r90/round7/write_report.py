import pathlib,json
out=pathlib.Path(__file__).resolve().parent;root=out.parent;best=json.loads((root/'LATEST_BEST.json').read_text())
lines=['# Q5 第七轮：提前去重、访问顺序与工作内存组合','',
'用户明确授权继续做并直接提交。起点：第19轮92.67分，原双侧动态国家数组SQL、16MiB数据库缓存、64MiB工作内存、维护256MiB、共享并行哈希、全局/查询各1 worker、JIT off。所有原最佳文件保留，本轮未改变索引或额外统计。','',
'## 从执行计划出发的假设','',
'原方案为了让价格读取并行，先自连接取价格，再按国家/明细主键去重。只有4条多余输出，但排序/去重仍处理约7.3万条结果。尝试先按国家、订单、供应商的窄整数键去重，随后取该键对的所有原始明细。这样不会把同一订单/供应商的多个真实明细错误合并，也不会把其重复相乘。','',
'代价是：Distinct/Group及Gather Merge之后的价格读取可能串行。不能仅以字段缩小判断更快。进一步按国家编号先聚合，利用既有顺序省掉按名称排序；另测按订单号排序取价格，试图改善页访问局部性。','',
'最新页访问证据：原方案一轮PG读约230015块，价格节点65777块；提前去重版约299202块，价格节点134974块；订单排序版约285887块，价格节点121662块。价格节点包含索引与堆页，读块是累计量而非唯一工作集，也不等于SSD读取。先集中收集键再读取价格会延长两次索引访问间隔，破坏即时复用的机会；顺序读取有所缓解，但需连同串行化和额外排序衡量。', '',
'参数组合：最终16MiB缓存下，工作内存从64MiB降到16/8/32MiB进行会话筛选，8MiB实际计划仍为单batch哈希、排序在内存中，故选其做官方对照。','',
'追加行号覆盖索引复测：在原即时取价格结构中，把行号放入(l_orderkey,l_suppkey) INCLUDE(l_linenumber)索引，命中后按明细主键取价格，从而删除自连接后的MAX/主键分组，并允许收入聚合留在并行分支。早期1GiB/旧筛选SQL测试过第三键行号索引，本次是新配置与INCLUDE变体的复测；必须同时计入更大索引的建设摊销。', '',
'## 预估计划与未执行候选','',
'单边/去掉冗余订单上下界使明细改为大索引扫描，直接读取价格版改为明细全表扫描，逐订单LATERAL版增加重复供应商主键探查并失去主要并行；只保存预估计划，未运行明显昂贵计划。','',
'复用单个动态国家数组的CTE最初触发ANY子查询重载类型错误；补显式integer[]转换后通过并测量。它只减少极小的重复集合构建，不预期独立产生显著提分，未选正式。没有使用被课程拒绝的enable_sort参数。','',
'## 本地测量','',
'每组2次计时；不是5次官方热中位数，不能把最快一次当稳定性能。各SQL另执行一次真实查询，逐国Decimal与金标准比较。','',
'| 组 | SQL | 工作内存覆盖 | 第1次(ms) | 第2次(ms) | 精确金额 |','|---|---|---|---:|---:|---|']
for f in ['screen_summary.json','refined_summary.json']:
 p=out/f
 if not p.exists():continue
 for d in json.loads(p.read_text()):
  vals=[x.get('execution_ms') for x in d['runs']];vals+= [None]*(2-len(vals));v=lambda x:f'{x:.3f}' if x is not None else '失败/未执行'
  lines.append(f"| {d['name']} | {d.get('sql',d.get('file'))} | {d.get('settings',{}).get('work_mem','64MB')} | {v(vals[0])} | {v(vals[1])} | {d.get('exact_decimal',False)} |")
lines+=['','环境存在明显负载漂移：同一候选有1.076s与5.505s，原基线也有1.134s与2.761s。不能据此作严格参数因果排名。最终是否提分以官方回执为准。','',
'21项只读边界核验覆盖5个提前去重版本及2个带行号版本×3类数据，含重复供应商明细、同名国家、异国供应商、日期边界、超范围折扣、NaN金额、空合格结果，与原SQL双向EXCEPT ALL均一致。真实数据也逐国精确金额一致。未用浮点近似替代金额。','',
'## 官方结果','',
'| 轮次 | 方案 | 节点 | 热中位(s) | 索引(s) | 有效(s) | 得分 |','|---|---|---|---:|---:|---:|---:|']
reg=json.loads((out/'candidates.json').read_text()) if (out/'candidates.json').exists() else {}
for n,desc in [(19,'此前最佳'),(22,'先去重键、直接按国家名汇总'),(23,'先去重键、先按国家编号汇总'),(24,'先去重键、按订单号顺序取价格'),(25,'原SQL、工作内存8MiB'),(26,'行号覆盖索引、即时精确取价格'),(27,'行号覆盖索引、内置PK、并行部分聚合')]:
 p=root/f'official_result_{n}_raw.json'
 if not p.exists():lines.append(f'| {n} | {desc} | 待完成 | — | — | — | — |');continue
 d=json.loads(p.read_text());r=d.get('result',{});v=r.get('timing',{})
 assert d['task_id']==json.loads((root/f'official_submission_{n}.json').read_text())['task']['task_id']
 lines.append(f"| {n} | {desc} | {r.get('node_id','—')} | {v.get('tuned_seconds',0):.6f} | {v.get('index_build_seconds',0):.6f} | {v.get('effective_seconds',0):.9f} | {r.get('query_score','—')} |")
lines+=['','提交前按本机实际目录生成服务器清单，通过本地课程规则、精确金额和服务器校验，再原样提交；核对接受文本一致。遵守5分钟提交间隔，逐次等待官方结束，无并发本机性能实验。不同节点/时段存在波动。','',
'## 实测判断','', '本轮第22–27次正式评测均通过正确性，分别89.05/88.63/90.16/89.51/87.64/87.22，没有超过92.67。提前去重缩小字段，但把价格读取放到并行合并之后并增加缓存外读页；订单顺序有所缓解，但未整体胜出。行号索引建设约120秒，较原104秒增加约16秒（摊销约80ms）；更大索引与内置PK额外访问量抵消了减少去重/并行聚合的收益。跨节点/时段仍影响微小分差，不将全部差异归于单一改动。', '',
'## 当前结果','',f"官方最高入口当前记录**{best['official_score']}**；热中位{best['timing']['tuned_seconds']:.6f}s，有效{best['timing']['effective_seconds']:.9f}s。状态{best['status']}；最终恢复是否完成以LATEST_BEST.json和本轮PROGRESS.md为准。",'',
'当前最佳SQL：../'+best['files']['sql']+'；配置：../'+best['files']['config']+'；回执：../'+best['files']['official_receipt']+'。','',
'原始预估计划、首两阶段30次本地计时与15次真实结果、行号阶段独立测量、边界核验、提交清单、规则校验及官方回执均保留；旧92.67方案、Q17资料未覆盖。','',
'[逐步记录](PROGRESS.md)；[全历史](../WORK_LOG_CN.md)。','']
lines+=['', '## 行号精确定位的后续发现', '',
'第一次INCLUDE行号改写虽然取消明细主键MAX去重，但保留冗余供应商等式时，优化器仍选行号覆盖索引取价格，并在Gather后汇总。移除由两侧相同主键保证的供应商等式（两侧即同一条lineitem，语义保持），计划转为内置lineitem_pkey精确查找，以及Partial/Finalize Aggregate；Gather实际传递10条国家部分汇总。', '',
'好计划特征仍不保证低耗时：行号覆盖索引的窄键扫描PG读约200696块，相比原154918块增多；内置PK取价格节点约121673块，相比原65777块增多。主键查找又涉及另一棵索引，需综合页访问、处理和建设成本。局部计时受负载和缓存状态影响，不作唯一因果归因。', '']
p=root/'runs/r7_exact_line_pk/metadata.json'
if p.exists():
 d=json.loads(p.read_text());lines+=['', '主键版逐次本地记录：'+json.dumps(d.get('runs',[]),ensure_ascii=False), '后两次中位(ms)：'+str(d.get('warm_median_ms')), '']
p=root/'runs/r7_exact_line/metadata.json'
if p.exists():
 d=json.loads(p.read_text());lines+=['', '## 行号方案的独立本地测量', '', '原始逐次记录：'+json.dumps(d.get('runs',[]),ensure_ascii=False), '', '后两次中位(ms)：'+str(d.get('warm_median_ms')),'本地建设API时间不替代官方建设计分。', '']
(out/'REPORT_CN.md').write_text('\n'.join(lines))
print('Report updated')
