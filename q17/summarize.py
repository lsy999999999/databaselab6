import csv
import io
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "q5"))
from summarize import render_plan

LABELS = {
    "baseline": "原始 SQL、默认参数、课程基线索引",
    "sql_window": "仅窗口平均改写",
    "rewrite_parameters": "窗口改写＋缓存与工作内存等参数",
    "aggregate_parameters": "预聚合 CTE 改写＋相同参数",
    "combined_final": "最终窗口改写＋参数＋64KB 零件局部索引",
}


def main():
    task = json.loads((ROOT / "official_result_raw.json").read_text())
    result = task["result"]
    timing = result["timing"]
    assert task["status"] == "succeeded" and result["query_score"] >= 60
    assert abs(statistics.median(timing["measured_runs_ms"])/1000-timing["tuned_seconds"]) < 1e-9
    assert abs(timing["tuned_seconds"]+timing["setup_seconds"]/200-timing["effective_seconds"]) < 1e-9
    score120 = min(100, 60*(math.log10(timing["effective_speedup"])/math.log10(120))**1.5)
    final = {"status": "passed", "query_id": "tpch_q17", "submission_id": task["submission_id"],
             "task_id": task["task_id"], "node_id": result["node_id"],
             "official_score": result["query_score"], "historical_best_score": result["historical_best_score"],
             "full_mark_threshold": 60, "correctness_passed": True, "timing": timing,
             "completed_at": task["completed_at"], "sql": "final.sql", "indexes": "final_indexes.sql",
             "config": "final.conf", "manifest": "final_manifest.yaml",
             "score_recomputed_with_manual_T120": round(score120, 2)}
    (ROOT / "official_final_result.json").write_text(json.dumps(final, ensure_ascii=False, indent=2))
    cases = []
    for name in LABELS:
        data = json.loads((ROOT / "runs" / name / "metadata.json").read_text())
        cases.append({"case": name, "first_ms": data["runs"][0]["execution_ms"],
                      "subsequent_ms": [x["execution_ms"] for x in data["runs"][1:]],
                      "median_ms": data["warm_median_ms"]})
    (ROOT / "local_results.json").write_text(json.dumps({"cases": cases, "official_result": final}, ensure_ascii=False, indent=2))
    lines = ["TPC-H Q17（第二题）调优实验记录，2026-12-08", "",
             "结果：官方 91.91 分，超过 60 分课程满分线；正确性校验通过。",
             f"官方基线 {timing['baseline_seconds']:.6f}s，五次热启动中位数 {timing['tuned_seconds']:.6f}s；索引构建 {timing['index_build_seconds']:.6f}s，统计构建 0s；按 200 次摊销后有效耗时 {timing['effective_seconds']:.8f}s，有效加速 {timing['effective_speedup']:.2f}x。",
             f"官方五次原始耗时（ms）：{timing['measured_runs_ms']}。首次正确性/预热执行为 {timing['warmup_ms']/1000:.3f}s，热启动成绩不能代表冷启动延迟。", "",
             "问题与方案", "原始查询全表扫描约 6000 万行明细，并在匹配目标零件后重复执行平均值子查询 61385 次。",
             "改写先筛选 Brand#23、MED BOX 的 2044 种零件，再利用课程已有明细零件号索引读取这批零件的全部 61385 条明细；使用 AVG(l_quantity) OVER (PARTITION BY l_partkey) 计算每种零件的平均数量，最后在外层筛选低于该平均值 20% 的明细并求和除以 7。",
             "品牌与包装只筛选零件，不会删除入选零件的任何明细；数量条件在窗口计算之后应用，因此均值仍包含该零件全部明细，与原相关子查询等价。",
             "新增的零件局部索引仅 64KB，消除 part 全表筛选；复用课程自带 dbqo_baseline_lineitem_partkey_idx，没有新建巨型明细索引。",
             "最终计划为零件 Index Only Scan → 明细 Index Scan → WindowAgg → 外层数量过滤 → SUM；没有相关子查询 SubPlan，也没有临时数据落盘。", "",
             "本地对照：每阶段记录首次执行，再测三次取后三次中位数；各组顺序执行。",
             "阶段\t首次(ms)\t后三次中位(ms)"]
    for case in cases:
        lines.append(f"{LABELS[case['case']]}\t{case['first_ms']:.3f}\t{case['median_ms']:.3f}")
    lines += ["", "测量说明", "本地基线已恢复课程默认参数，移除 Q5 学生索引和扩展统计，普通统计按默认采样 100 重新 ANALYZE；它是本地恢复后的基线，不是从未触碰的镜像快照。Q5 达标方案和官方 78.48 分仍完整保存在 ../q5/。",
              "首次执行没有主动清除操作系统缓存，因此不称为严格冷启动；同机缓存与负载会波动。额外在浏览器保存计划的一次观测为 3.296 秒，不替换已完成的三次测量或官方成绩。",
              "窗口改写和预聚合改写均与原题、课程标准 CSV 使用 Decimal 精确比对一致，见 equivalence.json；最终 SQL 还通过平台合规校验与独立官方结果比对。",
              "本题参数为一组组合变更，未隔离每项参数的独立效果。64KB 局部索引的比较保持窗口 SQL 和参数一致。",
              "评分以官方回执为准：91.91 分可按手册 T=120 复算。成绩页说明文字写 Q17=40，与本次回执的计分不一致，不用该文字替换官方得分。", "",
              "复现入口：final.sql、final_indexes.sql、final.conf、final_manifest.yaml。",
              "证据：runs/ 保存全部实际 JSON 计划和计时；actions/ 保存调优回执；official_result_raw.json 与 official_final_result.json 保存官方结果。",
              "提交使用实时 catalog → refresh-from-local → validate → submit-query，已核对实际任务清单与保存文件相同。",
              "浏览器中已选择 Q17 并暂存最终 SQL，保存了一条本地实际计划；成绩总览确认 Q5=78.48、Q17=91.91，2/4 已达满分线，合计 170.39。",
              "当前本地数据库保留 Q17 的参数与一项局部索引；Q5 索引和扩展统计已为本题基线移除，可按 q5/ 保存的方案重建。Q21、Q9 尚未开始。", "",
              "最终 SQL", (ROOT / "final.sql").read_text(), "最终索引", (ROOT / "final_indexes.sql").read_text(),
              "最终参数", (ROOT / "final.conf").read_text()]
    (ROOT / "实验记录.txt").write_text("\n".join(lines))
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["阶段", "首次毫秒", "后三次中位毫秒", "后三次毫秒"])
    for case in cases:
        writer.writerow([LABELS[case["case"]], case["first_ms"], case["median_ms"], json.dumps(case["subsequent_ms"])])
    (ROOT / "本地对照结果.csv").write_text(output.getvalue(), encoding="utf-8-sig")
    for name, target in [("baseline", "baseline_execution_plan.txt"), ("combined_final", "final_execution_plan.txt")]:
        plan = json.loads((ROOT / "runs" / name / "warm_2.json").read_text())[0]
        (ROOT / target).write_text(f"Execution Time: {plan['Execution Time']} ms\n" + "\n".join(render_plan(plan["Plan"])) + "\n")
    print(f"Verified official score {result['query_score']}; T=120 recomputation {score120:.2f}.")


if __name__ == "__main__":
    main()
