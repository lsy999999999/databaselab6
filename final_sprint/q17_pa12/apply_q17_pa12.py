#!/usr/bin/env python3
"""Apply the zero-IPC Parallel Append (12-branch) Q17 index & config locally (does NOT submit)."""
import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

DIR = Path(__file__).resolve().parent
LAB = DIR.parents[1]
CONTAINER = "dbqo-pg-2024201568"
RUNNER = "http://127.0.0.1:17890"
OWN_PREFIX = "idx_2024201568_"
TARGET_INDEX = "idx_2024201568_q17_part_filter"


def api(path, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(RUNNER + path, data=data, headers=headers, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def psql(text, timeout=180):
    res = subprocess.run(
        [
            "docker", "exec", "-i", CONTAINER,
            "psql", "-X", "-q", "-A", "-t", "-U", "student", "-d", "tpch_sf10",
            "-v", "ON_ERROR_STOP=1",
        ],
        input=text, text=True, capture_output=True, timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or res.stdout.strip())
    return res.stdout.strip()


def restart_if_needed(expected_sb):
    actual = psql("SHOW shared_buffers;")
    if actual == expected_sb:
        return
    print(f"Restarting {CONTAINER} to apply shared_buffers={expected_sb} (was {actual})...")
    subprocess.run(["docker", "restart", CONTAINER], check=True, capture_output=True, text=True, timeout=120)
    for _ in range(40):
        try:
            if psql("SHOW shared_buffers;", timeout=5) == expected_sb:
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError(f"Timed out waiting for shared_buffers={expected_sb}")


def main():
    parser = argparse.ArgumentParser(description="Stage Q17 PA12 (Parallel Append) index & config locally.")
    parser.add_argument("--copy", action="store_true", help="Copy q17_pa12.sql to macOS clipboard")
    parser.add_argument("--skip-verify", action="store_true", help="Skip semantic/full-result verification")
    args = parser.parse_args()

    conf_text = (DIR / "q17_pa12.conf").read_text()
    index_ddl = " ".join((DIR / "q17_index_1.sql").read_text().split()).rstrip(";")
    query_sql = (DIR / "q17_pa12.sql").read_text().strip()

    print("1/4 Applying Q17 PA12 PostgreSQL parameters via local-runner...")
    api("/api/v1/config", {"config_text": conf_text})
    restart_if_needed("768MB")

    print("2/4 Updating student indexes (preserving all built-in indexes and PKs)...")
    cat = api("/api/v1/catalog?database=tpch_sf10")
    own = {i["index_name"]: i["indexdef"] for i in cat["indexes"] if i["index_name"].startswith(OWN_PREFIX)}

    for idx_name, idx_def in list(own.items()):
        if idx_name != TARGET_INDEX or "INCLUDE" in idx_def.upper():
            print(f"  Dropping index: {idx_name}")
            api("/api/v1/tuning", {"query_id": "tpch_q17", "action": "index", "sql": f"DROP INDEX {idx_name}"}, timeout=120)
            own.pop(idx_name, None)

    if TARGET_INDEX not in own:
        print(f"  Creating {TARGET_INDEX}...")
        t0 = time.monotonic()
        resp = api("/api/v1/tuning", {"query_id": "tpch_q17", "action": "index", "sql": index_ddl}, timeout=180)
        print(f"  Created in {time.monotonic() - t0:.3f}s (ok={resp.get('ok')})")

    print("3/4 Verifying live catalog, settings, and Parallel Append EXPLAIN plan...")
    after = api("/api/v1/catalog?database=tpch_sf10")
    student_idxs = [i["index_name"] for i in after["indexes"] if i["index_name"].startswith(OWN_PREFIX)]
    assert student_idxs == [TARGET_INDEX], f"Unexpected student indexes: {student_idxs}"
    pending = [s["name"] for s in after["settings"] if s.get("pending_restart")]
    assert not pending, f"Settings still pending restart: {pending}"

    sb = psql("SHOW shared_buffers;")
    wpg = psql("SHOW max_parallel_workers_per_gather;")
    mpis = psql("SHOW min_parallel_index_scan_size;")
    assert sb == "768MB" and wpg == "2", (sb, wpg, mpis)

    plan_json = json.loads(psql("EXPLAIN (FORMAT JSON, SETTINGS) " + query_sql))
    root = plan_json[0]["Plan"]
    gather = root["Plans"][0]
    pagg = gather["Plans"][0]
    papp = pagg["Plans"][0]
    assert root["Node Type"] == "Aggregate" and root.get("Partial Mode") == "Finalize", root
    assert gather["Node Type"] == "Gather" and gather.get("Workers Planned") == 2, gather
    assert pagg["Node Type"] == "Aggregate" and pagg.get("Partial Mode") == "Partial", pagg
    assert papp["Node Type"] == "Append" and papp.get("Parallel Aware") is True, papp
    plan_str = json.dumps(plan_json)
    assert TARGET_INDEX in plan_str and "dbqo_baseline_lineitem_partkey_idx" in plan_str
    print(f"  OK: Finalize Aggregate -> Gather(W=2) -> Partial Aggregate -> Parallel Append (12 arms)")
    print(f"  OK: shared_buffers={sb}, max_parallel_workers_per_gather={wpg}, min_parallel_index_scan_size={mpis}, indexes={student_idxs}")

    if not args.skip_verify:
        print("4/4 Verifying semantic equivalence (6 edge cases) and full TPC-H SF10 result...")
        sys.path.insert(0, str(LAB / "final_sprint" / "cloud_1214"))
        from test import fixtures
        cases, gold = fixtures("q17")
        cases["neg_and_nan"] = (
            "part(p_partkey,p_brand,p_container) AS (VALUES (-10,'Brand#23','MED BOX'),(-20,'Brand#23','MED BOX'),(30,'Brand#23','MED BOX')), "
            "lineitem(l_partkey,l_quantity,l_extendedprice) AS (VALUES "
            "(-10,-100::numeric,50::numeric),(-10,-10::numeric,60::numeric),"
            "(-20,'NaN'::numeric,70::numeric),(-20,1::numeric,80::numeric),"
            "(30,NULL::numeric,90::numeric))"
        )
        checks = []
        for cname, cte in cases.items():
            checks.append(
                f"WITH {cte}, g AS ({gold}), c AS ({query_sql.rstrip(';')}) "
                f"SELECT '{cname}:' || (NOT EXISTS ((TABLE g EXCEPT ALL TABLE c) UNION ALL (TABLE c EXCEPT ALL TABLE g)));"
            )
        out = psql("\n".join(checks)).splitlines()
        assert all(line.endswith(":true") for line in out), f"Semantic check failed: {out}"
        val = psql(query_sql)
        assert val == "3295493.512857142857", f"Unexpected TPC-H result: {val}"
        print(f"  OK: All {len(cases)} edge cases passed; full result = {val}")

    if args.copy:
        subprocess.run(["pbcopy"], input=query_sql + "\n", text=True, check=True)
        print("SQL copied to macOS clipboard! Paste into workbench tab ②.")

    print("\nReady! Next steps in DBQO workbench (https://8.136.128.239):")
    print("  1. Refresh workbench and select TPC-H Q17")
    print("  2. Tab ② SQL 改写: paste q17_pa12.sql -> click '暂存到本浏览器'")
    print("  3. Tab ③ 索引调优 & ④ 数据库参数: verify ONLY idx_2024201568_q17_part_filter, shared_buffers=768MB, max_parallel_workers_per_gather=2, min_parallel_index_scan_size=512kB")
    print("  4. Tab ① 实际执行/预估计划: verify Finalize Aggregate -> Gather (Workers Planned: 2) -> Partial Aggregate -> Parallel Append")
    print("  5. Tab ⑥ 核对与官方提交: '同步本地状态到提交草稿' -> '校验合规性' -> '提交当前查询到官方评测'")


if __name__ == "__main__":
    main()
