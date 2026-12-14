import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
LAB = ROOT.parent
PARENTS = {'q17': 'q17_ics', 'q21': 'q21', 'q5': 'q5_r90'}
for tag, parent in PARENTS.items():
    folder = ROOT / tag
    folder.mkdir()
    best = json.loads((LAB / parent / 'LATEST_BEST.json').read_text())
    (folder / 'PREVIOUS_BEST.json').write_text(json.dumps(best, ensure_ascii=False, indent=2))
    files = {}
    for key in ['sql', 'config', 'manifest', 'official_receipt']:
        source = pathlib.Path(best['files'][key])
        if not source.is_absolute():
            source = LAB / parent / source
        name = {'sql': 'baseline.sql', 'config': 'baseline.conf',
                'manifest': 'baseline_manifest.yaml', 'official_receipt': 'baseline_receipt.json'}[key]
        shutil.copyfile(source, folder / name)
        files[key] = name
    catalog = best['files'].get('catalog')
    source = pathlib.Path(catalog) if catalog else LAB / 'q5_r90/r6_buffers16_catalog.json'
    if not source.is_absolute():
        source = LAB / parent / source
    shutil.copyfile(source, folder / 'baseline_catalog.json')
    files['catalog'] = 'baseline_catalog.json'
    best['files'] = files
    best['status'] = 'final_sprint_in_progress'
    (folder / 'LATEST_BEST.json').write_text(json.dumps(best, ensure_ascii=False, indent=2))
    (folder / 'WORK_LOG_CN.md').write_text('# ' + tag.upper() + ' final_sprint\n\n按用户指定顺序检查计划和语义，符合条件后提交云端。\n')

q17 = ROOT / 'q17'
(q17 / 'range.conf').write_text('''shared_buffers = 768MB
work_mem = 32MB
maintenance_work_mem = 512MB
effective_cache_size = 3GB
max_parallel_workers = 2
max_parallel_workers_per_gather = 1
parallel_setup_cost = 0
parallel_tuple_cost = 0
random_page_cost = 1.1
jit = off
''')
(q17 / 'indexes.json').write_text(json.dumps([
    "CREATE INDEX idx_2024201568_q17_part_filter ON part(p_partkey) WHERE p_brand = 'Brand#23' AND p_container = 'MED BOX'"
], indent=2))

def intervals(step, count, column):
    cuts = [step * i for i in range(1, count)]
    predicates = [f'{column} < {cuts[0]}']
    predicates.extend(f'{column} >= {left} AND {column} < {right}'
                      for left, right in zip(cuts, cuts[1:]))
    predicates.append(f'{column} >= {cuts[-1]}')
    return predicates

for count, step in [(4, 500000), (8, 250000)]:
    branches = []
    lateral_branches = []
    for predicate in intervals(step, count, 'p.p_partkey'):
        branches.append(f'''SELECT SUM(l_extendedprice) AS revenue
FROM (
 SELECT l.l_extendedprice,l.l_quantity,
 AVG(l.l_quantity) OVER (PARTITION BY l.l_partkey) AS mean_q
 FROM part p JOIN lineitem l ON l.l_partkey=p.p_partkey
 WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND {predicate}
) t WHERE l_quantity < 0.2*mean_q''')
        lateral_branches.append(f'''SELECT SUM(v.revenue) AS revenue
FROM part p CROSS JOIN LATERAL (
 SELECT SUM(t.l_extendedprice) AS revenue
 FROM (SELECT l.l_extendedprice,l.l_quantity,AVG(l.l_quantity) OVER () AS mean_q
 FROM lineitem l WHERE l.l_partkey=p.p_partkey) t
 WHERE t.l_quantity < 0.2*t.mean_q
) v
WHERE p.p_brand='Brand#23' AND p.p_container='MED BOX' AND {predicate}''')
    for kind, queries in [('window', branches), ('lateral', lateral_branches)]:
        query = 'SELECT SUM(revenue)/7.0 AS avg_yearly FROM (\n' + '\nUNION ALL\n'.join('('+q+')' for q in queries) + '\n) batches;\n'
        (q17 / f'range{count}_{kind}.sql').write_text(query)

q21 = ROOT / 'q21'
(q21 / 'include.conf').write_text((q21 / 'baseline.conf').read_text().replace('shared_buffers = 32MB', 'shared_buffers = 16MB') + '\nparallel_setup_cost = 0\nparallel_tuple_cost = 0\n')
(q21 / 'key_counts.sql').write_text((q21 / 'baseline.sql').read_text())
saop = (LAB / 'q21/supplier_counts.sql').read_text().replace("WHERE n.n_name='SAUDI ARABIA'", "WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey")
assert 'ORDER BY sk.s_suppkey' in saop
(q21 / 'saop_ordered.sql').write_text(saop)
include_indexes = [
    'CREATE INDEX idx_2024201568_q21_late_supplier ON lineitem(l_suppkey) INCLUDE(l_orderkey) WHERE l_receiptdate > l_commitdate',
    'CREATE INDEX idx_2024201568_q21_late_order ON lineitem(l_orderkey) INCLUDE(l_suppkey) WHERE l_receiptdate > l_commitdate',
    "CREATE INDEX idx_2024201568_q21_finished ON orders(o_orderkey) WHERE o_orderstatus = 'F'"
]
(q21 / 'include_indexes.json').write_text(json.dumps(include_indexes, indent=2))
(q21 / 'group_indexes.json').write_text(json.dumps(include_indexes[1:], indent=2))
for count, step in [(2, 30000000), (4, 15000000)]:
    branches = []
    for predicate in intervals(step, count, 'l.l_orderkey'):
        branches.append(f'''SELECT g.l_suppkey,SUM(g.numwait) AS numwait
FROM (
 SELECT l.l_orderkey,MIN(l.l_suppkey) AS l_suppkey,COUNT(*) AS numwait
 FROM lineitem l
 WHERE l.l_receiptdate>l.l_commitdate AND l.l_suppkey IS NOT NULL AND {predicate}
 GROUP BY l.l_orderkey
 HAVING MIN(l.l_suppkey)=MAX(l.l_suppkey)
 AND MIN(l.l_suppkey)=ANY(ARRAY(
 SELECT sk.s_suppkey FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
 WHERE n.n_name='SAUDI ARABIA' ORDER BY sk.s_suppkey))
) g JOIN orders o ON o.o_orderkey=g.l_orderkey
WHERE o.o_orderstatus='F'
AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=g.l_orderkey AND l2.l_suppkey<>g.l_suppkey)
GROUP BY g.l_suppkey''')
    query = 'SELECT s.s_name,SUM(c.numwait)::bigint AS numwait\nFROM (\n' + '\nUNION ALL\n'.join('('+q+')' for q in branches) + '\n) c JOIN supplier s ON s.s_suppkey=c.l_suppkey\nGROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;\n'
    (q21 / f'group_range{count}.sql').write_text(query)

q5 = ROOT / 'q5'
shutil.copyfile(LAB / 'q5_r90/round6/buffers16.conf', q5 / 'cover16.conf')
(q5 / 'cover_indexes.json').write_text(json.dumps([
    'CREATE INDEX idx_2024201568_q5_customer_nation ON customer(c_nationkey,c_custkey)',
    "CREATE INDEX idx_2024201568_q5_orders_1994 ON orders(o_orderkey) INCLUDE(o_custkey) WHERE o_orderdate >= DATE '1994-01-01' AND o_orderdate < DATE '1995-01-01'",
    'CREATE INDEX idx_2024201568_q5_line_cover ON lineitem(l_orderkey) INCLUDE(l_suppkey,l_extendedprice,l_discount)'
], indent=2))
(q5 / 'cover_direct.sql').write_text('''SELECT n.n_name,SUM(totals.revenue) AS revenue
FROM (
 SELECT c.c_nationkey,SUM(k.l_extendedprice*(1-k.l_discount)) AS revenue
 FROM customer c JOIN orders o ON o.o_custkey=c.c_custkey
 JOIN lineitem k ON k.l_orderkey=o.o_orderkey
 AND k.l_orderkey>=o.o_orderkey AND k.l_orderkey<=o.o_orderkey
 JOIN supplier s ON s.s_suppkey=k.l_suppkey AND s.s_nationkey=c.c_nationkey
 WHERE c.c_nationkey=ANY(ARRAY(SELECT cn.n_nationkey FROM nation cn
 JOIN region cr ON cr.r_regionkey=cn.n_regionkey WHERE cr.r_name='ASIA'))
 AND s.s_nationkey=ANY(ARRAY(SELECT sn.n_nationkey FROM nation sn
 JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name='ASIA'))
 AND o.o_orderdate>=DATE '1994-01-01' AND o.o_orderdate<DATE '1995-01-01'
 GROUP BY c.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
''')
print('final_sprint baselines and requested candidates prepared')
