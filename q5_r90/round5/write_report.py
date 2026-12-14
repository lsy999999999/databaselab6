import pathlib,json
root=pathlib.Path(__file__).resolve().parents[1];best=json.loads((root/'LATEST_BEST.json').read_text())
lines=['# Q5 第五轮：64/32MiB直接正式评测','',
'用户明确要求64MiB、32MiB直接正式提交。本轮不做多轮本地性能筛选；仅切换shared_buffers，其余SQL/参数保持一致，并核对实际缓存、精确结果与课程清单。',
'共同参数：maintenance_work_mem=256MB、global/query worker1、enable_parallel_hash=on、JIT off；SQL为../round3/double_initarray.sql。原窄双键和两小索引不变，无扩展统计。','',
'## 正式结果','',
'| 轮次 | shared_buffers | 节点 | 热中位(s) | 索引(s) | 有效(s) | 得分 |','|---|---|---|---:|---:|---:|---:|']
for i,size in [(16,'128MiB（此前达标）'),(17,'64MiB'),(18,'32MiB')]:
 p=root/f'official_result_{i}_raw.json'
 if not p.exists():
  lines.append(f'| {i} | {size} | 待完成 | — | — | — | — |');continue
 t=json.loads(p.read_text());r=t.get('result',{});v=r.get('timing',{})
 lines.append(f"| {i} | {size} | {r.get('node_id','—')} | {v.get('tuned_seconds',0):.6f} | {v.get('index_build_seconds',0):.3f} | {v.get('effective_seconds',0):.6f} | {r.get('query_score','—')} |")
lines+=['',
'每组在课程接口接受后重启本地容器，实际核对缓存值，再逐国精确Decimal比较，规则/服务器清单校验通过后提交。服务端接受的manifest_text与保存清单逐字一致。',
'平台冷却期间等待服务端规定时间后原样提交，未重复提交已接受任务。64MiB与32MiB的清单分别保存在../r5_buffers64_manifest.yaml、../r5_buffers32_manifest.yaml，原始分数在official_result_17/18_raw.json。',
'不同评测节点、缓存初始状态及共享资源会影响微小差距。本轮能确定各正式候选分数，不能把跨节点差异全当作缓存大小的因果效应。','',
'## 当前最佳与恢复','',
f"最高正式成绩：**{best['official_score']}**；目标90已达到：{best['target_reached']}。",f"状态：{best['status']}。",f"最佳SQL：../{best['files']['sql']}；配置：../{best['files']['config']}；清单：../{best['files']['manifest']}；原始回执：../{best['files']['official_receipt']}。",'',
'两组正式对照已完成。当前本机实际参数、原索引和平台草稿已同步92.16分的32MiB版本，最终精确金额及清单再次校验通过，无未结束正式任务。复核见本目录final_*文件。','',
'[逐步过程](PROGRESS.md)；[全历史](../WORK_LOG_CN.md)；[最佳入口](../LATEST_BEST.json)。','']
(root/'round5/REPORT_CN.md').write_text('\n'.join(lines))
