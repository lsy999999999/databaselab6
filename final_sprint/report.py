import datetime
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
lines = ['# final_sprint 实验报告', '', datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(), '',
         '起点Q17=93.79、Q21=98.22、Q5=92.67、Q9=100.00，总384.68。Q9无新增提交。', '',
         '|题目|轮次与方案|状态/节点|热秒|建设秒|有效秒|官方分数|',
         '|---|---|---|---:|---:|---:|---:|']
bests = {}
for tag in ['q17', 'q21', 'q5']:
    folder = ROOT / tag
    bests[tag] = json.loads((folder / 'LATEST_BEST.json').read_text())
    registry_file = folder / 'candidates.json'
    registry = json.loads(registry_file.read_text()) if registry_file.exists() else {}
    for number, candidate in registry.items():
        receipt = folder / f'official_result_{number}_raw.json'
        if not receipt.exists():
            lines.append(f'|{tag}|{number} {candidate["name"]}|待完成|—|—|—|—|')
            continue
        task = json.loads(receipt.read_text())
        result = task.get('result', {})
        timing = result.get('timing', {})
        lines.append(f'|{tag}|{number} {candidate["name"]}|{result.get("node_id",task["status"])}|'
                     f'{timing.get("tuned_seconds",0):.6f}|{timing.get("setup_seconds",0):.6f}|'
                     f'{timing.get("effective_seconds",0):.9f}|{result.get("query_score","失败")}|')
lines.extend(['', '## 计划检查与未提交候选', '', '|题目|候选|允许提交|计划结论|', '|---|---|---|---|'])
for tag in ['q17', 'q21', 'q5']:
    check_file = ROOT / tag / 'PLAN_CHECKS.json'
    if not check_file.exists():
        continue
    for name, check in json.loads(check_file.read_text()).items():
        lines.append(f'|{tag}|{name}|{check["eligible_for_submission"]}|{check["reason"]}|')
lines.extend(['', '## 当前保留最高', '', '|题目|本轮前|当前最高|', '|---|---:|---:|'])
for tag, best in bests.items():
    previous = json.loads((ROOT / tag / 'PREVIOUS_BEST.json').read_text())
    lines.append(f'|{tag}|{previous["official_score"]:.2f}|{best["official_score"]:.2f}|')
total = round(100 + sum(best['official_score'] for best in bests.values()), 2)
lines.extend(['|q9|100.00|100.00|', '', f'历史最高总分 **{total:.2f}/400**。'])
for tag, best in bests.items():
    links = []
    for key, label in [('sql','SQL'),('config','参数'),('catalog','目录'),('manifest','清单'),('official_receipt','回执')]:
        target = pathlib.Path(best['files'][key])
        if not target.is_absolute():
            target = ROOT / tag / target
        links.append(f'[{label}]({os.path.relpath(target, ROOT)})')
    lines.extend(['', '- ' + tag.upper() + '最佳复现 ' + ' · '.join(links)])
findings = ROOT / 'FINDINGS_CN.md'
if findings.exists():
    lines.extend(['', findings.read_text()])
if (ROOT / 'FINAL_CHECKS.json').exists():
    lines.extend(['', '最终核验见[FINAL_CHECKS.json](FINAL_CHECKS.json)。'])
(ROOT / 'REPORT_CN.md').write_text('\n'.join(lines) + '\n')
(ROOT / 'SCORES.json').write_text(json.dumps({'total':total,'bests':bests},ensure_ascii=False,indent=2))
print('Saved best total', total)
