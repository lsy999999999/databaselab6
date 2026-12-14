"""Sequential, recorded Q17 measurements through the course container."""
import argparse
import datetime
import json
import pathlib
import statistics
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parent
CONTAINER = "dbqo-pg-2024201568"


def sql(text, settings=None, timeout=240):
    options = {"statement_timeout": "180000", **(settings or {})}
    pgoptions = " ".join(f"-c {k}={v}" for k, v in options.items())
    command = ["docker", "exec", "-i", "-e", f"PGOPTIONS={pgoptions}", CONTAINER,
               "psql", "-X", "-q", "-A", "-t", "-U", "student", "-d", "tpch_sf10",
               "-v", "ON_ERROR_STOP=1", "-P", "pager=off"]
    started = time.monotonic()
    result = subprocess.run(command, input=text, text=True, capture_output=True, timeout=timeout)
    elapsed = time.monotonic() - started
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip(), elapsed, result.stderr.strip()


def measure(name, source, settings, repeats):
    destination = ROOT / "runs" / name
    destination.mkdir(parents=True, exist_ok=False)
    query = pathlib.Path(source).read_text()
    (destination / "query.sql").write_text(query)
    meta = {"case": name, "started_at": datetime.datetime.now().astimezone().isoformat(),
            "settings": settings, "repeats": repeats, "runs": [],
            "method": "First execution kept separately; median uses subsequent executions only."}
    environment_sql = """
SELECT json_build_object(
 'settings', (SELECT json_object_agg(name, current_setting(name)) FROM pg_settings
              WHERE name IN ('shared_buffers','work_mem','effective_cache_size',
                 'maintenance_work_mem','max_parallel_workers_per_gather','jit',
                 'random_page_cost','default_statistics_target')),
 'indexes', (SELECT json_agg(indexdef ORDER BY indexname) FROM pg_indexes
             WHERE schemaname='public' AND indexname LIKE 'idx_2024201568_%'),
 'lineitem_orderkey_n_distinct', (SELECT n_distinct FROM pg_stats
             WHERE schemaname='public' AND tablename='lineitem' AND attname='l_orderkey'));
"""
    environment, _, _ = sql(environment_sql)
    (destination / "environment.json").write_text(json.dumps(json.loads(environment), indent=2))
    (destination / "metadata.json").write_text(json.dumps(meta, indent=2))
    for i in range(repeats + 1):
        phase = "first" if i == 0 else f"warm_{i}"
        try:
            output, wall, notices = sql("EXPLAIN (ANALYZE, BUFFERS, VERBOSE, SETTINGS, FORMAT JSON) " + query, settings)
            plan = json.loads(output)
            (destination / f"{phase}.json").write_text(json.dumps(plan, indent=2))
            item = {"phase": phase, "execution_ms": plan[0]["Execution Time"],
                    "planning_ms": plan[0]["Planning Time"], "wall_seconds": wall,
                    "notices": notices}
        except Exception as error:
            item = {"phase": phase, "error": str(error)}
            meta["runs"].append(item)
            (destination / "metadata.json").write_text(json.dumps(meta, indent=2))
            print(json.dumps(item), flush=True)
            raise
        meta["runs"].append(item)
        (destination / "metadata.json").write_text(json.dumps(meta, indent=2))
        print(json.dumps(item), flush=True)
    meta["warm_median_ms"] = statistics.median(item["execution_ms"] for item in meta["runs"][1:])
    meta["completed_at"] = datetime.datetime.now().astimezone().isoformat()
    (destination / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({"case": name, "warm_median_ms": meta["warm_median_ms"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("query")
    parser.add_argument("--settings", default="{}")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    measure(args.name, args.query, json.loads(args.settings), args.repeats)
