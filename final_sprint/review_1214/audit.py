import json,csv,statistics
from pathlib import Path
D=Path(__file__).resolve().parent
L=D.parents[1]
rows={}
for f in L.glob('**/official*result*raw.json'):
    t=json.loads(f.read_text())
    t=t.get('task',t)
    r=t.get('result') or {}
    if not r.get('ok'):continue
    q=t['query_id'][5:]
    v=r['timing']
    target=dict(q5=15,q17=120,q21=15,q9=5.5)[q]
    ms=v['effective_seconds']*1000
    hot=v['measured_runs_ms']
    assert abs(statistics.median(hot)-1000*v['tuned_seconds'])<0.01
    assert abs(ms-statistics.median(hot)-v['setup_seconds']*5)<0.01
    manifests=[p.stem for p in f.parent.glob('*manifest*.yaml') if p.read_text().strip()==t['manifest_text'].strip()]
    name=min(manifests,key=lambda s:s.startswith(('final','baseline')),default=f.stem).replace('_manifest','')
    rows[t['task_id']]=dict(query=q,score=r['query_score'],node=r['node_id'],candidate=name,hot_ms=statistics.median(hot),range_ms=round(max(hot)-min(hot),3),setup_s=v['setup_seconds'],effective_ms=round(ms,6),**{f'goal{i}_ms':round(v['baseline_seconds']*1000/target**((i/60)**(2/3)),6) for i in (93,95,98,100)},source=str(f.relative_to(L)),task=t['task_id'])
ordered=sorted(rows.values(),key=lambda x:(x['query'],x['effective_ms']))
with (D/'rounds.csv').open('w') as out:
    w=csv.DictWriter(out,fieldnames=ordered[0])
    w.writeheader()
    w.writerows(ordered)
for r in ordered:
    print(r['query'],r['score'],r['node'][-1],r['candidate'],r['hot_ms'],round(r['setup_s'],2),round(r['effective_ms'],2))
for q in ['q5','q17','q21']:
    first=next(i for i in ordered if i['query']==q)
    print(first)
def visit(n,d=0):
    print(' '*d,n['Node Type'],n.get('Alias',''),n.get('Join Type',''),n['Plan Rows'],n['Actual Rows'],n['Actual Loops'],n['Shared Read Blocks'],n.get('Actual Total Time'))
    for c in n.get('Plans',[]):visit(c,d+1)
visit(json.loads((L/'q5_r90/round6/diagnostics/baseline_2.plan.json').read_text())[0]['Plan'])
