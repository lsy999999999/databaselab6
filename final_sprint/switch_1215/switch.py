import argparse, subprocess
import json,sys,datetime,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
L=D.parents[1]
sys.path.insert(0,str(D.parent))
import harness as h, course_api
def bind(out):
    h.ROOT=h.common.ROOT=h.common.LAB=h.official.LAB=course_api.ROOT=out
def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False))
def indexes(cat):
    return {i['index_name']:i['indexdef'] for i in cat['indexes']}
def stage(tag):
    if tag not in ('q17','q21','q5') or not __debug__:
        raise ValueError('Use python3 without -O and specify q5, q17 or q21')
    out=D/datetime.datetime.now().strftime('switch_%Y%m%d_%H%M%S_%f')
    f=out/tag
    f.mkdir(parents=True)
    bind(out)
    print(out)
    p=D.parent/'q17_1215'
    if tag=='q5':
        p=L/'q5/manual_1215'
        conf=p/'q5.conf'
        src=p/'B_orders.sql'
        ref=D.parent/'q5/baseline_catalog.json'
    else:
        conf=D.parent/'manual_1215'/('q17_wide_serial.conf' if tag=='q17' else 'q21_dual16.conf')
        src=p/'local_rows.sql' if tag=='q17' else L/'gemini_tests/q21/baseline.sql'
        ref=L/'gemini_tests'/tag/('gem_q17_wide_window_catalog.json' if tag=='q17' else 'gem_q21_late32_catalog.json')
    shutil.copyfile(conf,f/'settings.conf')
    shutil.copyfile(src,f/'candidate.sql')
    ddl=[s.read_text().strip() for s in sorted(p.glob(tag+'_index_*.sql'))]
    assert len(ddl)==(1 if tag=='q17' else 3)
    expected=indexes(json.loads(ref.read_text()))
    before=h.catalog()
    save(f/'initial.json',before)
    own='idx_2024201568_'
    builtins=lambda m:{k:v for k,v in m.items() if not k.startswith(own)}
    assert builtins(indexes(before))==builtins(expected)
    if any(name in expected and expected[name]!=definition
           for name,definition in indexes(before).items() if name.startswith(own)):
        h.set_indexes('tpch_'+tag,'clear',[])
    h.stage(tag,'apply',ddl,'settings.conf')
    after=h.catalog()
    save(f/'ready.json',after)
    assert indexes(after)==expected
    assert not any(x.get('pending_restart') for x in after['settings'])
    q=(f/'candidate.sql').read_text()
    plan=json.loads(h.sql('EXPLAIN (FORMAT JSON, SETTINGS) '+q)[0])
    save(f/'plan.json',plan)
    used=[name for name in expected if name in json.dumps(plan)]
    print('SHOW shared_buffers',h.sql('SHOW shared_buffers')[0],used)
    if tag in ('q5','q21'):
        missing=[name for name in expected if name.startswith(own) and name not in used]
        if missing:
            raise RuntimeError('计划未使用预期索引，请先检查计划，暂勿提交：'+str(missing))
    if tag=='q5':
        def walk(node):
            yield node
            for child in node.get('Plans',[]):
                yield from walk(child)
        nodes=list(walk(plan[0]['Plan']))
        gathers=sum(n['Node Type'] in ('Gather','Gather Merge') for n in nodes)
        parallel=any(n['Node Type']=='Append' and n.get('Parallel Aware') for n in nodes)
        print('Gather',gathers,'Parallel Append',parallel)
        if any(n.get('Alias')=='k' and 'o_orderkey' not in n.get('Index Cond','')
               for n in nodes if n.get('Relation Name')=='lineitem'):
            raise RuntimeError('明细 k 未按订单号定位，建议跳过本轮。')
    if tag=='q17':
        assert 'idx_2024201568_q17_part_par' in used and 'dbqo_baseline_lineitem_partkey_idx' in used
        sys.path.insert(0,str(D.parent/'cloud_1214'))
        from test import fixtures
        cases,gold=fixtures(tag)
        tests=[f'WITH {v}, g AS ({gold}), c AS ({q.strip().rstrip(";")}) SELECT NOT EXISTS ((TABLE g EXCEPT ALL TABLE c) UNION ALL (TABLE c EXCEPT ALL TABLE g));' for v in cases.values()]
        assert h.sql('\n'.join(tests))[0].splitlines()==['t']*len(cases)
        value=h.sql(q)[0]
        assert value=='3295493.512857142857'
        save(f/'verified.json',dict(cases=list(cases),full=value,used=used))
        print('Q17 verified',value)
    print('Local setup complete',tag,src)
    return q

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tag',choices=['q5','q17','q21'])
    parser.add_argument('--copy',action='store_true',help='Copy verified query to macOS clipboard')
    args=parser.parse_args()
    query=stage(args.tag)
    if args.copy:
        subprocess.run(['pbcopy'],input=query,text=True,check=True)
        print(args.tag.upper(),'查询已复制，请粘贴到工作台②。尚未提交。')
