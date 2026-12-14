import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABELS = {
    "baseline": "原始基线",
    "parameters_only": "仅参数（64MB work_mem、并行、关闭 JIT 等）",
    "sql_only": "仅 SQL 改写（提前过滤、逐订单查明细）",
    "indexes_only": "仅订单局部索引与明细覆盖索引",
    "combined_lookup": "两索引＋参数＋强制逐订单查明细 SQL",
    "combined_statistics": "两索引＋参数＋高精度 ANALYZE，恢复原始 SQL",
    "final_buffers_candidate": "缓存候选：再加客户索引与 1GB 共享缓存，原始 SQL",
    "final_with_statistics": "最终版本：三索引＋完整参数＋持久化统计，原始 SQL",
}


def render_plan(node, depth=0):
    label = node["Node Type"]
    if node.get("Relation Name"):
        label += " on " + node["Relation Name"]
    if node.get("Index Name"):
        label += " using " + node["Index Name"]
    details = [f"actual_ms={node.get('Actual Total Time')}",
               f"rows={node.get('Actual Rows')}", f"loops={node.get('Actual Loops')}",
               f"estimated_rows={node.get('Plan Rows')}"]
    for key in ["Heap Fetches", "Shared Hit Blocks", "Shared Read Blocks",
                "Temp Read Blocks", "Temp Written Blocks", "Hash Batches"]:
        if key in node:
            details.append(f"{key}={node[key]}")
    lines = ["  " * depth + label + "  " + "; ".join(details)]
    for child in node.get("Plans", []):
        lines.extend(render_plan(child, depth+1))
    return lines


def main():
    summary = json.loads((ROOT / "local_results.json").read_text())
    rows = summary["cases"]
    text = [
        "TPC-H Q5 调优实验记录（2026-12-08）", "",
        "当前方案", "保留课程原始 SQL，不改写计算逻辑。创建三项索引，调整参数，并在提高采样精度后执行 ANALYZE lineitem。",
        "最终 SQL：final.sql；索引：final_indexes.sql；参数：final.conf；统计步骤：final_statistics.sql；提交清单：final_manifest.yaml。",
        "Q17、Q21、Q9 尚未开始。", "",
        "查询逻辑", "统计 1994 年亚洲各国中客户与供应商同属一国的销售收入：SUM(l_extendedprice * (1 - l_discount))，按国家聚合并按收入降序排列。",
        "保留 customer、orders、lineitem、supplier、nation、region 六张核心表及全部连接、过滤条件。", "",
        "本地测量", "每个阶段单独保存首次执行，随后执行三次并取后三次中位数；不清空操作系统缓存，因此首次执行不等于严格冷启动。各次依次执行，没有人为并发跑多组查询。",
        "阶段\t首次执行(s)\t后三次中位(s)\t相对本机基线加速",
    ]
    for row in rows:
        text.append(f"{LABELS[row['case']]}\t{row['first_ms']/1000:.3f}\t{row['warm_median_ms']/1000:.3f}\t{row['local_speedup']:.2f}x")
    text.extend([
        "", "解释与局限",
        "1. 原始计划全表扫描约 6000 万行明细与 1500 万行订单；订单与客户哈希表均分为 16 批，发生约 1GiB 临时数据读写。",
        "2. 仅 SQL 改写未带来稳定改善：虽然缩小到 456771 个候选订单、1825856 条明细，但大量主键查找仍需要回表。保留该失败对照，不采用为最终 SQL。",
        "3. 明细覆盖索引消除金额字段回表；1994 年订单局部索引约 49MB，避免读取整个约 2GB 的订单表；客户国家索引只读取亚洲客户的键。",
        "4. 初始 l_orderkey 的 n_distinct 约 398507，优化器预计单订单 151 条明细；提高 default_statistics_target 至 1000 并 ANALYZE 后约为 3849826，预估降至约 16 条。实际约 4 条，统计误估仍存在，但原始 SQL 已自动选择并行嵌套循环与索引访问。",
        "5. 原始参数到优化参数的对照是一组参数组合的效果；最后阶段同时增加客户索引和 1GB 缓存，未单独隔离二者贡献。",
        "6. 本机各次耗时有波动。额外在网页保存执行计划的一次观测为 5.501 秒，不加入预先完成的三次中位数，也不将本机加速比当官方成绩。",
        "7. 最终持久化统计版本的本地后三次为 4.800 / 5.951 / 3.644 秒，中位数 4.800 秒。较早的缓存候选中位数 2.829 秒保留为历史候选，不能代替最终版本的最新测量。",
        "8. 本地部分阶段的缓存和数据统计状态不同，结果用于说明调优过程；最后是否达标以官方隔离评测的实际重放和摊销结果为准。",
        "9. 后续建立 stx_2024201568_q5_order_supplier 多列统计，官方回执明确记录创建统计并执行 ANALYZE。扩展统计定义本身不直接修复跨表连接选择率；它使统计刷新明确进入云端重放，单列统计精度同时提高。",
        "", "正确性", "final.sql 与 original.sql 字节一致；最终查询输出 5 行，与课程包的标准 CSV 按国家和精确十进制收入逐行一致。详见 equivalence_final_candidate.json 和 final_candidate_result.csv。",
        "", "建索引与统计成本", "订单索引的本地客户端墙钟耗时约 10.18 秒。明细索引请求超过初始 40 秒客户端超时，但随后在数据库中正常建成且 indisvalid=true；没有重复构建，本地精确构建耗时缺失。ANALYZE lineitem 客户端墙钟约 19.26 秒。正式摊销使用官方评测记录，不能用缺失的本地耗时推算官方分数。",
        "", "提交注意", "一键提交接口 submit-current-query 曾从旧连接记录生成清单，遗漏 INCLUDE、WHERE、客户索引与配置，首次得分 14.97。之后从实时 catalog 生成草稿，经平台校验通过，使用 submit-query 提交同一份服务器生成清单；不手工篡改提交 YAML。第二次完整索引/参数方案未包含统计定义，得分 35.53，统计构建耗时为 0。第三次清单包含扩展统计定义，云端明确执行 ANALYZE，得分 78.48。前两次运行节点 judge-class3，最终运行节点 judge-class2，节点变化与调优变化同时发生，不能将官方耗时差单独归因于统计信息。",
        "", "证据文件", "runs/ 各阶段保存首次及三次后续执行的完整 JSON 计划和计时；local_results.json 保存汇总；actions/ 保存调优请求和回执；official_*.json 保存官方提交与任务状态。",
        "", "最终参数", (ROOT / "final.conf").read_text().strip(),
        "", "最终索引", (ROOT / "final_indexes.sql").read_text().strip(),
    ])
    final = ROOT / "official_final_result.json"
    if final.exists():
        text.extend(["", "正确清单的官方评测结果", final.read_text()])
    else:
        text.extend(["", "官方结果", "等待正确清单完成官方隔离评测，尚不填写分数。"])
    (ROOT / "实验记录.txt").write_text("\n".join(text) + "\n")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["阶段", "首次执行秒", "后三次中位秒", "本机加速比", "后三次原始耗时毫秒"])
    for row in rows:
        writer.writerow([LABELS[row["case"]], row["first_ms"]/1000, row["warm_median_ms"]/1000,
                         row["local_speedup"], json.dumps(row["warm_ms"])])
    (ROOT / "本地对照结果.csv").write_text(output.getvalue(), encoding="utf-8-sig")
    for name, target in [("baseline", "baseline_execution_plan.txt"),
                         ("final_with_statistics", "final_execution_plan.txt")]:
        plan = json.loads((ROOT / "runs" / name / "warm_2.json").read_text())[0]
        lines = [f"Execution Time: {plan['Execution Time']} ms", f"Planning Time: {plan['Planning Time']} ms"]
        lines.extend(render_plan(plan["Plan"]))
        (ROOT / target).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
