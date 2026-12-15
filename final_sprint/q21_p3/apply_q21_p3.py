from pathlib import Path
import json
import sys
import datetime

LAB = Path(__file__).resolve().parents[2]
FINAL = LAB / "final_sprint"
OUT = Path(__file__).resolve().parent

sys.path.insert(0, str(FINAL))
import harness

INDEX_NAME = "idx_2024201568_q21_exists_cover"

INDEX_DDL = """
CREATE INDEX idx_2024201568_q21_exists_cover
ON lineitem (l_orderkey)
INCLUDE (l_suppkey)
"""

EXPECTED = "USING btree (l_orderkey) INCLUDE (l_suppkey)"

print("\n========== Q21 P3: COVERING INDEX ==========")

# 1. 更新Q21索引清单，但保留原有三个索引
manifest = FINAL / "q21" / "include_indexes.json"
indexes = json.loads(manifest.read_text())

indexes = [
    x for x in indexes
    if INDEX_NAME not in x
]
indexes.append(" ".join(INDEX_DDL.split()))

manifest.write_text(
    json.dumps(indexes, indent=2, ensure_ascii=False) + "\n"
)

(OUT / "indexes.json").write_text(
    json.dumps(indexes, indent=2, ensure_ascii=False)
)

# 2. 检查当前索引目录
before = harness.catalog()

existing = next(
    (x for x in before["indexes"]
     if x["index_name"] == INDEX_NAME),
    None
)

if existing:
    if EXPECTED not in existing["indexdef"]:
        raise RuntimeError(
            "同名索引已存在，但定义不匹配，请先检查目录。"
        )
    print("OK: Index already exists.")
else:
    print("Creating Q21 covering index...")

    action_name = (
        "q21_p3_create_exists_cover_"
        + datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    response = harness.local_action(
        action_name,
        "/api/v1/tuning",
        {
            "query_id": "tpch_q21",
            "action": "index",
            "sql": INDEX_DDL.strip()
        }
    )

    print("Create response:", response.get("message", response.get("ok")))

# 3. 更新统计信息
print("\nAnalyzing lineitem...")

_, analyze_time, notices = harness.sql(
    "ANALYZE public.lineitem;",
    timeout=300
)

print(f"ANALYZE completed: {analyze_time:.2f}s")

# 4. 检查真实数据库索引目录
after = harness.catalog()

record = next(
    (x for x in after["indexes"]
     if x["index_name"] == INDEX_NAME),
    None
)

if not record:
    raise RuntimeError("FAILED: New index not found in catalog.")

if not record["is_valid"]:
    raise RuntimeError("FAILED: Index is not valid.")

if EXPECTED not in record["indexdef"]:
    raise RuntimeError("FAILED: Index definition mismatch.")

(OUT / "catalog_after.json").write_text(
    json.dumps(after, indent=2, ensure_ascii=False)
)

print("\nOK: Index successfully installed.")
print("Index:", record["index_name"])
print("Definition:", record["indexdef"])
print("Size:", record["size"])
print("Valid:", record["is_valid"])

# 5. 使用当前Q21 SQL检查真实执行计划
query_path = FINAL / "q21" / "baseline.sql"
query = query_path.read_text()

print("\nRunning EXPLAIN ANALYZE...")

plan_text, wall, notices = harness.sql(
    "EXPLAIN (ANALYZE, BUFFERS, SETTINGS, FORMAT JSON)\n" + query,
    timeout=300
)

plan_data = json.loads(plan_text)

(OUT / "plan_after.json").write_text(
    json.dumps(plan_data, indent=2, ensure_ascii=False)
)

root = plan_data[0]["Plan"]

def walk(node):
    if node.get("Alias") == "l2":
        print("\n========== L2 SCAN ==========")
        print("Node Type:", node.get("Node Type"))
        print("Index Name:", node.get("Index Name"))
        print("Actual Rows:", node.get("Actual Rows"))
        print("Loops:", node.get("Actual Loops"))
        print("Heap Fetches:", node.get("Heap Fetches"))
        print("Shared Read Blocks:", node.get("Shared Read Blocks"))

    for child in node.get("Plans", []):
        walk(child)

walk(root)

execution_ms = plan_data[0]["Execution Time"]

print("\n========== RESULT ==========")
print(f"Execution Time: {execution_ms:.2f} ms")

if any(
    n.get("Alias") == "l2"
    and n.get("Node Type") == "Index Only Scan"
    and n.get("Index Name") == INDEX_NAME
    for n in collect_nodes(root)
):
    print("SUCCESS: L2 uses the new Index Only Scan.")
else:
    print("WARNING: Index exists, but L2 has not selected it.")

print("\nSaved:")
print(OUT / "indexes.json")
print(OUT / "catalog_after.json")
print(OUT / "plan_after.json")


def collect_nodes(node):
    result = [node]
    for child in node.get("Plans", []):
        result.extend(collect_nodes(child))
    return result
