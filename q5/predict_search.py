
from pathlib import Path
import sys
import json
import re
import csv
import statistics

sys.path.insert(0, str(Path("remaining").resolve()))
from experiment import sql

BASE = Path("final_sprint/q5/baseline.sql")
CANDIDATES = Path("q5/predicate_search_v1")

OUT = Path("q5/predicate_validation_v1")
OUT.mkdir(parents=True, exist_ok=True)

NAMES = ["baseline", "r2_ok", "r4_ok", "r4_okli"]
ROUNDS = 5


def load_query(name):
    path = BASE if name == "baseline" else (
        CANDIDATES / f"{name}.sql"
    )

    query = path.read_text().strip()

    query = re.sub(
        r"\s+ORDER BY\s+revenue\s+DESC\s*;?\s*$",
        "",
        query,
        flags=re.IGNORECASE
    )

    return query.rstrip(";")


queries = {name: load_query(name) for name in NAMES}


# 1. Bidirectional exact result validation
print("========== CORRECTNESS ==========")

for name in NAMES[1:]:

    check = f"""
    WITH b AS ({queries["baseline"]}),
         c AS ({queries[name]}),
         d1 AS (
             SELECT * FROM b
             EXCEPT ALL
             SELECT * FROM c
         ),
         d2 AS (
             SELECT * FROM c
             EXCEPT ALL
             SELECT * FROM b
         )
    SELECT
        (SELECT COUNT(*) FROM d1),
        (SELECT COUNT(*) FROM d2);
    """

    output, _, _ = sql(check, timeout=240)

    values = [int(x) for x in output.split("|")]

    print(name, "difference:", values)

    if values != [0, 0]:
        raise RuntimeError(
            f"{name} is NOT equivalent to baseline!"
        )

print("All candidates passed exact result validation.")


# 2. Warm up each candidate once
print("\n========== WARMUP ==========")

for name in NAMES:
    query = queries[name]

    output, _, _ = sql(
        "EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON) "
        + query,
        timeout=240
    )

    document = json.loads(output)
    print(name, document[0]["Execution Time"], "ms")


# 3. Interleaved repeated measurements
results = {name: [] for name in NAMES}

print("\n========== MEASUREMENTS ==========")

for round_id in range(ROUNDS):

    # Rotate the order to reduce order-related bias
    offset = round_id % len(NAMES)
    order = NAMES[offset:] + NAMES[:offset]

    for name in order:

        output, _, _ = sql(
            "EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON) "
            + queries[name],
            timeout=240
        )

        document = json.loads(output)[0]
        plan = document["Plan"]

        item = {
            "name": name,
            "round": round_id + 1,
            "execution_ms": document["Execution Time"],
            "planning_ms": document["Planning Time"],
            "shared_hit": plan.get("Shared Hit Blocks", 0),
            "shared_read": plan.get("Shared Read Blocks", 0),
            "temp_read": plan.get("Temp Read Blocks", 0),
            "temp_written": plan.get("Temp Written Blocks", 0),
        }

        results[name].append(item)

        with (OUT / f"{name}_round{round_id+1}.json").open("w") as f:
            json.dump(document, f, indent=2)

        print(item, flush=True)


# 4. Summary
summary = []

for name, items in results.items():

    times = [x["execution_ms"] for x in items]

    summary.append({
        "name": name,
        "median_ms": statistics.median(times),
        "min_ms": min(times),
        "max_ms": max(times),
        "shared_hit_median": statistics.median(
            x["shared_hit"] for x in items
        ),
        "shared_read_median": statistics.median(
            x["shared_read"] for x in items
        )
    })

summary.sort(key=lambda x: x["median_ms"])

with (OUT / "summary.csv").open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

print("\n========== FINAL RANKING ==========")

for x in summary:
    print(x)

print("\nSaved:", OUT.resolve())
