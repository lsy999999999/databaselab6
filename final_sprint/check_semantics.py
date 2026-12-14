import ast
import json
import re
import sys
import harness

ROOT = harness.ROOT
LAB = harness.LAB

def assignment(path, name):
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)

def compare(tag, fixtures, candidates, gold_path, output_name='semantic_checks.json'):
    gold = gold_path.read_text().strip().rstrip(';')
    checks = []
    for case, definitions in fixtures.items():
        for name in candidates:
            candidate = (ROOT / tag / (name + '.sql')).read_text().strip().rstrip(';')
            query = ('WITH ' + definitions + ', gold AS (' + gold + '), candidate AS (' + candidate + ') '
                     'SELECT NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM candidate) '
                     'UNION ALL (SELECT * FROM candidate EXCEPT ALL SELECT * FROM gold));')
            result, _, _ = harness.sql(query)
            assert result == 't', (tag, case, name, result)
            checks.append({'candidate': name, 'case': case, 'passed': True})
    (ROOT / tag / output_name).write_text(json.dumps(checks, indent=2))
    harness.log('tpch_' + tag, f'{len(checks)}项独立小数据边界通过。')

mode = sys.argv[1]
if mode == 'q17':
    base = assignment(LAB / 'q17_ics/check_semantics.py', 'base')
    cases = {
        'duplicates_threshold_empty_negative': base,
        'nan_quantity': base.replace('(19,1,-5,20.00,-10.00)', "(19,1,-5,'NaN'::numeric,-10.00)"),
        'nan_price': base.replace('(12,1,2,1.00,20.00)', "(12,1,2,1.00,'NaN'::numeric)"),
        'empty': base.replace('Brand#23', 'OtherBrand'),
        'null_quantity': base.replace('(19,1,-5,20.00,-10.00)', '(19,1,-5,NULL::numeric,-10.00)'),
    }
    keys = [-2147483648, 499999, 500000, 999999, 1000000, 1499999, 1500000, 2147483647]
    parts = ','.join(f"({key},'Brand#23','MED BOX')" for key in keys)
    lines = ','.join(f'({i*2+j},1,{key},{qty}::numeric,{10+i+j}::numeric)'
                     for i, key in enumerate(keys) for j, qty in enumerate([1,20]))
    cases['all_partition_boundaries_and_int_extremes'] = ('part(p_partkey,p_brand,p_container) AS (VALUES ' + parts + '),'
        'lineitem(l_orderkey,l_linenumber,l_partkey,l_quantity,l_extendedprice) AS (VALUES ' + lines + ')')
    compare('q17', cases, ['range4_window','range8_window','range4_lateral','range8_lateral'], LAB/'q17/original.sql')
elif mode == 'q21':
    base = assignment(LAB / 'q21/check_candidates_v2.py', 'defs')
    prefix, tail = base.split('orders(', 1)
    mapping = {1:14999999,2:15000000,3:29999999,4:30000000,5:44999999,6:45000000,7:-1,8:2147483647}
    tail = re.sub(r'\((\d+),', lambda match: '(' + str(mapping.get(int(match[1]),int(match[1]))) + ',', tail)
    cases = {
        'duplicate_late_lines_and_supplier_names': base,
        'empty_saudi': base.replace('SAUDI ARABIA', 'OTHER2'),
        'all_unfinished': base.replace("'F'", "'O'"),
        'order_partition_boundaries': prefix + 'orders(' + tail,
        'null_supplier_late_line': base[:-1] + ",(1,NULL,DATE '2000-01-02',DATE '2000-01-01'))",
    }
    compare('q21', cases, ['key_counts','saop_ordered','group_range2','group_range4'], LAB/'q21/original.sql')
elif mode == 'q5':
    base = assignment(LAB/'q5_r90/round7/check_semantics.py','ctes')
    cases = {
        'duplicate_supplier_names_dates': base,
        'nan_price': base.replace('(600,1,11,30,1.25)', "(600,1,11,'NaN'::numeric,1.25)"),
        'empty_region': base.replace("(0,'ASIA')", "(0,'OTHER')"),
        'null_price': base.replace('100::numeric(15,2)', 'NULL::numeric(15,2)'),
        'null_discount': base.replace('0.10::numeric(15,2)', 'NULL::numeric(15,2)'),
    }
    compare('q5', cases, ['cover_direct'], LAB/'q5/original.sql')
