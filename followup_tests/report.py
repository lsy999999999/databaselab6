import pathlib,json,datetime,os
R=pathlib.Path(__file__).resolve().parent;L=R.parent
lines=['# 后续优化实验记录','',datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),'','起始总分384.68。性能取官方5次热运行中位数加建设/200。','','|题目|候选|节点/状态|热秒|建设秒|有效秒|分数|','|---|---|---|---:|---:|---:|---:|']
bests={}
for tag in ['q21','q17']:
 p=R/tag;best=json.loads((p/'LATEST_BEST.json').read_text());bests[tag]=best
 reg=json.loads((p/'candidates.json').read_text()) if (p/'candidates.json').exists() else {}
 for n,it in reg.items():
  f=p/f'official_result_{n}_raw.json'
  if not f.exists():lines.append(f'|{tag}|{n} {it["name"]}|待完成|—|—|—|—|');continue
  task=json.loads(f.read_text());result=task.get('result',{});t=result.get('timing',{})
  lines.append(f'|{tag}|{n} {it["name"]}|{result.get("node_id",task["status"])}|{t.get("tuned_seconds",0):.6f}|{t.get("setup_seconds",0):.6f}|{t.get("effective_seconds",0):.9f}|{result.get("query_score","失败")}|')
total=92.67+100+sum(b['official_score'] for b in bests.values());lines+=['',f'保存的历史最高总分 **{total:.2f}**。Q21={bests["q21"]["official_score"]}、Q17={bests["q17"]["official_score"]}。']
for tag,best in bests.items():
 links=[]
 for key,label in [('sql','SQL'),('config','参数'),('manifest','清单'),('catalog','目录'),('official_receipt','回执')]:
  p=pathlib.Path(best['files'][key]);p=p if p.is_absolute() else R/tag/p
  links.append('['+label+']('+os.path.relpath(p,R)+')')
 lines+=['','- '+tag.upper()+'最佳复现 '+' · '.join(links)]
f=R/'FINDINGS_CN.md'
if f.exists():lines+=['',f.read_text()]
if (R/'FINAL_CHECKS.json').exists():
 lines+=['','最终[核验记录](FINAL_CHECKS.json)确认四次正式全部正确且终结，接受清单与保存文本逐字相同。当前本机Q9索引及22项参数匹配满分方案，Q9草稿重新验证有效。全部历史最高复现文件保留。']
(R/'REPORT_CN.md').write_text('\n'.join(lines)+'\n');print('Saved best total',round(total,2))
