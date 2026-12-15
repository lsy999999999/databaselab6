from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path("remaining").resolve()))
from experiment import sql

query = Path(
    "final_sprint/q5/baseline.sql"
).read_text().strip().rstrip(";")

cases = {
    "hash_only": {
        "enable_nestloop": "off",
        "enable_mergejoin": "off"
    },
    "merge_only": {
        "enable_nestloop": "off",
        "enable_hashjoin": "off"
    }
}

def walk(node, depth=0):
    name = node["Node Type"]

    if name in {
        "Hash Join",
        "Merge Join",
        "Nested Loop",
        "Seq Scan",
        "Index Scan",
        "Index Only Scan",
        "Gather",
        "Gather Merge",
        "Aggregate",
        "Unique",
        "Sort"
    }:
        print(
            "  " * depth,
            name,
            node.get("Alias", ""),
            node.get("Index Name", ""),
            "rows =", node.get("Plan Rows"),
            "cost =", node.get("Total Cost")
        )

    for child in node.get("Plans", []):
        walk(child, depth + 1)


for name, settings in cases.items():
    print("\n==========", name, "==========")

    output, elapsed, _ = sql(
        "EXPLAIN (VERBOSE, SETTINGS, FORMAT JSON) " + query,
        settings=settings,
        timeout=120
    )

    result = json.loads(output)[0]
    plan = result["Plan"]

    walk(plan)

    large_scans = []

    def check_scans(node):
        if (
            node.get("Relation Name") == "lineitem"
            and node.get("Plan Rows", 0) > 1_000_000
        ):
            large_scans.append(node)

        for child in node.get("Plans", []):
            check_scans(child)

    check_scans(plan)

    if large_scans:
        print("WARNING: 大规模 lineitem 扫描，不建议直接执行 ANALYZE")

    print("Planning time:", result.get("Planning Time"))