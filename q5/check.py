
from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path("remaining").resolve()))
from experiment import sql

for name in ["range2_all", "range4_all"]:
    print("\n==========", name, "==========")

    query = Path(
        f"q5/range_search/{name}.sql"
    ).read_text().strip().rstrip(";")

    output, elapsed, _ = sql(
        "EXPLAIN (ANALYZE, BUFFERS, SETTINGS, VERBOSE, FORMAT JSON) "
        + query,
        timeout=120
    )

    result = json.loads(output)[0]
    plan = result["Plan"]

    print("Planning:", result.get("Planning Time"))
    print("Execution:", result.get("Execution Time"))

    def walk(node, depth=0):
        name = node["Node Type"]

        if name in {
            "Append", "Parallel Append",
            "Gather", "Gather Merge",
            "Nested Loop", "Hash Join",
            "Index Scan", "Index Only Scan",
            "Seq Scan", "Aggregate", "Sort"
        }:
            print(
                "  " * depth,
                name,
                node.get("Alias", ""),
                node.get("Index Name", ""),
                "estimated =", node.get("Plan Rows"),
                "actual =", node.get("Actual Rows"),
                "loops =", node.get("Actual Loops"),
                "hit =", node.get("Shared Hit Blocks"),
                "read =", node.get("Shared Read Blocks"),
                "workers =", node.get("Workers Launched")
            )

        for child in node.get("Plans", []):
            walk(child, depth + 1)

    walk(plan)
