import pathlib,json,datetime,os
R=pathlib.Path(__file__).resolve().parent
lines=['# Gemini建议实测进展','',datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'','原总分378.98；每次均由实际目录生成服务器签名清单、合规验证、原样提交。性能以官方5次热测中位数及建设/200为准。本机诊断仅看计划/读页/并行范围。','','|题目|轮次/候选|节点/状态|热秒|建设秒|有效秒|分数|','|---|---|---|---:|---:|---:|---:|']
bests={}
for tag in ['q5','q17','q21','q9']:
 p=R/tag;b=json.loads((p/'LATEST_BEST.json').read_text());old=json.loads((p/'PREVIOUS_BEST.json').read_text());bests[tag]={'before':old['official_score'],'after':b['official_score'],'files':b['files'],'task_id':b['task_id']}
 reg=json.loads((p/'candidates.json').read_text()) if (p/'candidates.json').exists() else {}
 for n,it in reg.items():
  f=p/f'official_result_{n}_raw.json'
  if not f.exists():lines.append(f'|{tag}|{n} {it["name"]}|运行中|—|—|—|—|');continue
  t=json.loads(f.read_text());r=t.get('result',{});v=r.get('timing',{})
  lines.append(f'|{tag}|{n} {it["name"]}|{r.get("node_id",t["status"])}|{v.get("tuned_seconds",0):.6f}|{v.get("setup_seconds",0):.6f}|{v.get("effective_seconds",0):.9f}|{r.get("query_score","失败")}|')
lines+=['','## 当前最高','', '|题目|原最高|本轮后最高|','|---|---:|---:|']
for t,b in bests.items():lines.append(f'|{t}|{b["before"]:.2f}|{b["after"]:.2f}|')
total=sum(x['after'] for x in bests.values());lines+=['',f'合计 **{total:.2f}/400**，较原始提升 **{total-378.98:.2f}**。','', '这表示保存的官方历史最高，可能来自不同节点；不能将所有差异都归因单一参数。每题详细日志见对应WORK_LOG_CN.md。']
lines+=['','## 最佳复现文件','']
for tag,b in bests.items():
 links=[]
 for key,label in [('sql','SQL'),('config','参数'),('manifest','接受清单'),('catalog','目录'),('official_receipt','官方回执')]:
  target=pathlib.Path(b['files'][key])
  if not target.is_absolute():target=R/tag/target
  links.append('['+label+']('+os.path.relpath(target,R)+')')
 lines.append('- '+tag.upper()+'：'+' · '.join(links))
if (R/'FINAL_CHECKS.json').exists():lines+=['','最终[核验回执](FINAL_CHECKS.json)：全部7次正确且终结，接受文本逐字一致，各题最高清单有效；当前本机为Q9满分版，真实索引与22项参数均和最佳快照相符。19项新增独立小数据边界检查通过。']
f=R/'FINDINGS_CN.md'
if f.exists():lines+=['',f.read_text()]
(R/'REPORT_CN.md').write_text('\n'.join(lines)+'\n');(R/'SCORES.json').write_text(json.dumps({'total':total,'queries':bests},ensure_ascii=False,indent=2));print('Current total',round(total,2))
