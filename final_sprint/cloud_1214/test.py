from run import *
from hashlib import sha256
import ast
def fixtures(tag):
    src=ast.parse((R/'check.py').read_text())
    for node in src.body:
        if isinstance(node,ast.For) and node.target.id=='tag':
            code=node.body[:next(i for i,x in enumerate(node.body) if isinstance(x,ast.For))]
    env={'LAB':L,'tag':tag,'ast':ast}
    fn=next(n for n in src.body if isinstance(n,ast.FunctionDef) and n.name=='assignment')
    exec(compile(ast.Module([fn]+code,[]),'<fixtures>','exec'),env)
    return env['cases'],env['gold']
def verify(tag,name):
    f=D/tag
    assert tag in base
    buf=h.sql('SHOW shared_buffers')[0]
    assert buf==dict(q17='768MB',q21='32MB',q5='16MB')[tag],buf
    query=(R/(tag+'_'+('paired' if name=='single' else name)+'.sql')).read_text()
    if name=='single':
        query=query.split('UNION ALL')[0].replace(' AND p.p_partkey < 500000','')+') t;\n'
    query=query.strip().rstrip(';')
    (f/(name+'.sql')).write_text(query+';\n')
    with contextlib.redirect_stdout(io.StringIO()):
        rows=h.explain(tag,name,query)
    root=load(f/(name+'.plan.json'))[0]['Plan']
    def descendants(n):
        yield n
        for c in n.get('Plans',[]):yield from descendants(c)
    def find(n,k,v):return [x for x in descendants(n) if x.get(k)==v]
    def bytype(n,v):return find(n,'Node Type',v)
    gathers=bytype(root,'Gather Merge')+bytype(root,'Gather')
    if tag=='q21':
        ok=any(find(g,'Partial Mode','Partial') and any(find(s,'Alias','l2') and find(s['Plans'][0],'Join Type','Anti') and find(s['Plans'][0],'Alias','o') for s in find(g,'Join Type','Semi')) for g in gathers)
        ok=ok and find(root,'Alias','l2')[0].get('Index Name')=='lineitem_pkey'
    if tag=='q17':
        ok=len(gathers)==(1 if name=='single' else 4) and all(find(g,'Index Name','dbqo_baseline_lineitem_partkey_idx') for g in gathers)
    if tag=='q5':
        ok=any(g['Plans'][0]['Node Type']=='Unique' for g in bytype(root,'Aggregate')) and any(find(g,'Alias','li') and find(g,'Alias','k') for g in gathers)
    print(tag,name,'buffers',buf,'gathers',len(gathers),'plan',ok)
    assert ok
    cases,gold=fixtures(tag)
    tests=[f'WITH {defs}, gold AS ({gold}), ctest AS ({query}) SELECT NOT EXISTS ((SELECT * FROM gold EXCEPT ALL SELECT * FROM ctest) UNION ALL (SELECT * FROM ctest EXCEPT ALL SELECT * FROM gold));' for defs in cases.values()]
    answers=h.sql('BEGIN READ ONLY;\n'+'\n'.join(tests)+'\nROLLBACK;')[0].splitlines()
    assert answers==['t']*len(tests),answers
    checks=dict(plan_passed=ok,sql_sha256=sha256((f/(name+'.sql')).read_bytes()).hexdigest(),show_shared_buffers=buf,passed_cases=list(cases))
    save(f/(name+'_checks.json'),checks)
    print('Boundary tests',len(tests),'passed')
if __name__=='__main__':
    tag,name,num=sys.argv[1:4]
    assert (tag,name) in [('q21','late_bounds'),('q21','late_both'),('q17','paired'),('q17','single'),('q5','reuse'),('q5','reuse_late')]
    verify(tag,name)
    if int(num):
        t=h.launch_submit(tag,int(num),'c1214_'+tag+'_'+name,name+'.sql','settings.conf')
        print('Complete',t['status'])
