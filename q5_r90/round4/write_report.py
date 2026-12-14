import pathlib,json,datetime
root=pathlib.Path(__file__).resolve().parents[1];best=json.loads((root/'round4/FINAL_BEST.json' if (root/'round4/FINAL_BEST.json').exists() else root/'LATEST_BEST.json').read_text())
lines=['# Q5 第四轮：ICS方向实际实验','',f"当前正式最高：**{best['official_score']}**；90目标是否达到：{best['target_reached']}。当前状态以LATEST_BEST.json和PROGRESS.md为准。",'',
'## 范围与验证','',
'用户明确要求把ICS候选实际运行。本轮从87.59开始，测试带安全回退的精确定点计算、最终SQL私有哈希、缓存分配和固定同一索引的建设配置。原始SQL及官方最高均保留，Q17材料不改。','',
'金额/折扣为numeric(15,2) NOT NULL，没有折扣值域CHECK。因此整数分支只用于折扣[0,1]且金额非NaN，其他输入回退原numeric公式。最大整数乘积小于10^17，最后除10000.0000保留精度。9个边界例及两个候选五国Decimal结果完全一致，但这不代表一定更快。','',
'缓存大小是启动参数，每次通过课程接口设定后重启本地容器，核对实际字节数；新SQL的缓存试验显式保留parallel hash on。首次运行与后三次分开。旧512MiB试验环境文件也确认为512MiB，并非只写配置未生效。','',
'本机耗时有明显负载漂移，不能把不同时段的中位数当作严格因果排名；正式评测才决定得分。块I/O与CPU计数包括运行期间容器后台活动。cgroup pgfault包括minor fault，不等于磁盘缺页。','',
'## 本地查询测量','',
'| 组 | 首次(ms) | 后续次数 | 后续中位数(ms) | 状态 |','|---|---:|---:|---:|---|']
for p in sorted((root/'runs').glob('r4_*/metadata.json')):
 d=json.loads(p.read_text());runs=d['runs'];first=runs[0].get('execution_ms') if runs else None;warm=[x['execution_ms'] for x in runs[1:] if 'execution_ms' in x]
 fmt=lambda v:f'{v:.3f}' if v is not None else '—'
 lines.append(f"| {d['case']} | {fmt(first)} | {len(warm)} | {fmt(d.get('warm_median_ms'))} | {'完成' if d.get('warm_median_ms') is not None else '进行中或失败，见原始记录'} |")
lines+=['','## 读页、缓存与CPU证据','',
'512/768MiB缓存后三次PG读块约230000；1GiB约203809–224873。128MiB曾跑出0.946s的单次热运行，但后三次中位3.379s且波动强，不能用最好单次预测分数。128MiB四次总pgfault约31万，1GiB约125万；减少不等于已证明耗时全部来自缺页。详细cgroup快照在 *_counters.json。',
'原I/O诊断表明热运行很多读页由OS缓存供给、没有临时读写。本轮重启后OS页缓存仍可能保留，cgroup计费归属也可能变化；不能用重启后的计数与此前长期运行状态作绝对内存压力比较。',
'现有容器没有perf/pidstat。本轮继续用计划、CPU/块I/O及内存计数观察，没有硬件cache-miss或函数级CPU采样证据。','',
'## 相同索引的建设对照','',
'三个建设案例固定1GiB shared_buffers、原SQL、相同lineitem(orderkey,suppkey)索引、query worker1和parallel hash on。维护内存/全局工作进程分别512MiB/1、256MiB/1、512MiB/2。只移除学生索引，课程主键/内置索引保持。',
'观察到建设进度sorting live tuples，实际1个并行工作进程等候BuffileRead，说明建设阶段有外部排序临时文件读取；这不与查询热运行的缓存命中矛盾。','',
'| 建设组 | API墙钟(s) | 临时文件增量 | 临时字节增量(GiB) | 容器读(GiB) | 容器写(GiB) |','|---|---:|---:|---:|---:|---:|']
for p in sorted((root/'round4').glob('build*_build_counters.json')):
 d=json.loads(p.read_text());v=d['delta']['io'];rd=sum(z.get('rbytes',0) for z in v.values());wr=sum(z.get('wbytes',0) for z in v.values());a=d['temp_before'];b=d['temp_after']
 lines.append(f"| {p.stem.replace('_build_counters','')} | {d['api_timing']['wall_seconds']:.3f} | {b['temp_files']-a['temp_files']} | {(b['temp_bytes']-a['temp_bytes'])/2**30:.3f} | {rd/2**30:.3f} | {wr/2**30:.3f} |")
lines+=['','API墙钟不是正式计分的index_build_seconds；不同时间负载、OS缓存和文件写回会影响读写量与速度，只有正式重放验证后才能计作提分。','',
'## 正式评测','',
'| 轮次 | 方案 | 节点 | 热中位(s) | 索引(s) | 有效(s) | 分数 |','|---|---|---|---:|---:|---:|---:|']
reg=json.loads((root/'round4/candidates.json').read_text())
for i in [12]+sorted(map(int,reg)):
 p=root/f'official_result_{i}_raw.json'
 if not p.exists():continue
 t=json.loads(p.read_text());r=t.get('result',{});v=r.get('timing',{});name='第三轮最佳' if i==12 else reg[str(i)]['name']
 lines.append(f"| {i} | {name} | {r.get('node_id','—')} | {v.get('tuned_seconds',0):.6f} | {v.get('index_build_seconds',0):.3f} | {v.get('effective_seconds',0):.6f} | {r.get('query_score','—')} |")
lines+=['','## 当前最佳入口','',
f"SQL：../{best['files']['sql']}；配置：../{best['files']['config']}；回执：../{best['files']['official_receipt']}。",'',
f"有效耗时{best['timing']['effective_seconds']:.9f}秒；90阈值2.111559866秒。是否达标以官方分数为准。",'',
'本轮13组本地性能实验、52次执行测量、4次正式评测已完成；正式90.16达标。精确定点改写未胜，私有哈希正式86.38未胜；缓存768/128MiB分别87.75/89.19，最终组合90.16。正式索引建设仍103.626秒，不能将本地建设快慢当作正式收益。', '', '随后用户已要求64/32MiB直接正式提交，进度见../round5/PROGRESS.md；不覆盖本轮达标快照。', '', '[逐步记录](PROGRESS.md)；[全历史](../WORK_LOG_CN.md)；[当前最佳](../LATEST_BEST.json)。','']
(root/'round4/REPORT_CN.md').write_text('\n'.join(lines))
