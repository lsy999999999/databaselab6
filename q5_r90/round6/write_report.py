import pathlib,json,re
out=pathlib.Path(__file__).resolve().parent;root=out.parent
lines=['# Q5 第六轮：缓存邻域、系统诊断与文献','',
'用户授权16MiB与32MiB附近缓存直接正式提交，并要求复核B树、两份课程PPT、CMU ICS/CSAPP和论文。仅本轮三组缓存对照改变shared_buffers，其余SQL、索引、参数不变。','',
'## 官方对照','',
'| 轮次 | 缓存(MiB) | 节点 | 热中位(s) | 建索引(s) | 有效(s) | 得分 |',
'|---|---:|---|---:|---:|---:|---:|']
for n,mb in [(18,32),(19,16),(20,24),(21,48)]:
 p=root/f'official_result_{n}_raw.json'
 if not p.exists():lines.append(f'| {n} | {mb} | 待完成 | — | — | — | — |');continue
 d=json.loads(p.read_text());r=d['result'];v=r['timing']
 assert d['task_id']==json.loads((root/f'official_submission_{n}.json').read_text())['task']['task_id']
 lines.append(f"| {n} | {mb} | {r['node_id']} | {v['tuned_seconds']:.6f} | {v['index_build_seconds']:.6f} | {v['effective_seconds']:.9f} | {r['query_score']:.2f} |")
lines+=['','每组实际重启并核对缓存值，逐国Decimal精确核验，通过本地规则与服务器清单校验，再原样提交；接受的manifest_text与保存文本完全一致。分配到相同节点类别也不代表资源状态相同，微小分差包含运行波动。','',
'## 32MiB最终方案的瓶颈复测','',
'第一次5995.692ms，随后1756.933/1910.156ms。后两次CPU累计3.538/3.855秒，内核CPU1.521/1.770秒；容器块读取增量为0，查询临时块读写为0。PG shared read约230020块，不能当作SSD读取。小哈希单批、Index Only Scan回表0次。仍有456771次窄索引探查、72985次价格读取。自连接产生72989行，仅4条额外重复，但去重算子仍处理全部约7.3万行。','',
'这支持关注CPU、缓冲页访问与数据搬运，但未做硬件cache/TLB/分支计数或函数级采样，不能据此断言某个底层函数是主因。详见diagnostics/。','',
'## 新增排序/哈希聚合筛选','',
'由最新诊断和课程的物理算子选择知识提出：用哈希聚合代替约7.3万行排序去重。只查看work_mem=128MB的预估计划，仍为Sorted，因此不盲目增大内存。enable_sort=off在会话中生成Hashed计划并通过五国Decimal核验。','',
'24MiB环境基线/哈希/哈希/基线四次分别2766.487/2135.361/2476.793/2131.433ms，波动明显，不能宣称确定加速。哈希聚合约11305KiB，1 batch，无落盘。这些测试只改变会话参数；与缓存官方清单分开。']
p=out/'hashagg_policy_result.json'
if p.exists():lines+=['', '课程参数接口结果：'+json.loads(p.read_text())['summary']]
lines+=['','## 课件和文献','',
'重新读取第9章192页、第10章129页，记录按真实演示顺序的页码。当前三种新增索引都是B-tree；课件的B+树索引与B+树数据存放必须区分。','',
'阅读CMU15-213三份讲义及CSAPP官方资源，核对局部性、工作集、分块、平均访问成本、指令依赖和分支预测。阅读CIDR2024 Predicate Transfer、PVLDB2026 RPT+、LeanStore、X100、HyPer等原文。课程和论文如何映射到本题、哪些已试/未试/不能直接部署，详见[SYSTEM_RESEARCH_CN.md](SYSTEM_RESEARCH_CN.md)。','',
'## 最终状态','']
best=json.loads((root/'LATEST_BEST.json').read_text());lines.append(f"最佳入口当前记录{best['official_score']}，状态{best['status']}；精确当前状态见../LATEST_BEST.json。")
lines+=['','[逐步记录](PROGRESS.md)；[全历史](../WORK_LOG_CN.md)。','']
(out/'REPORT_CN.md').write_text('\n'.join(lines))
ref=(root/'r5_buffers32_manifest.yaml').read_text();normalize=lambda t:re.sub(r'(?m)^  shared_buffers = \S+$','  shared_buffers = CONTROLLED',t)
checks=[]
for mb in [16,24,48]:
 p=root/f'r6_buffers{mb}_manifest.yaml'
 if p.exists():checks.append({'cache_mb':mb,'only_shared_buffers_differs':normalize(p.read_text())==normalize(ref)})
assert all(x['only_shared_buffers_differs'] for x in checks)
(out/'controlled_comparison.json').write_text(json.dumps(checks,indent=2))
print('Report updated; controlled manifests:',checks)
