import ast,json
import harness
r=harness.ROOT/'q21';source=harness.LAB/'q21/check_candidates_v2.py'
tree=ast.parse(source.read_text());defs=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='defs' for t in n.targets))
gold=(r/'baseline.sql').read_text().strip().rstrip(';');candidate=(r/'late_status.sql').read_text().strip().rstrip(';');results=[]
for name,d in [('duplicate_late_lines_names',defs),('no_saudi',defs.replace('SAUDI ARABIA','OTHER2')),('all_unfinished',defs.replace("'F'","'O'"))]:
 output,_,_=harness.sql('WITH '+d+',g AS ('+gold+'),c AS ('+candidate+') SELECT NOT EXISTS ((SELECT * FROM g EXCEPT ALL SELECT * FROM c) UNION ALL (SELECT * FROM c EXCEPT ALL SELECT * FROM g));')
 assert output=='t',(name,output);results.append({'case':name,'passed':True})
(r/'semantic_checks.json').write_text(json.dumps(results,indent=2));print('Q21 late-status boundary checks passed',len(results))
