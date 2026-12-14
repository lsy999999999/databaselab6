import ast,json,pathlib
import harness
lab=harness.LAB;r=harness.ROOT/'q9'
tree=ast.parse((lab/'q9/check_semantics.py').read_text());defs=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='defs' for t in n.targets))
gold=(lab/'q9/original.sql').read_text().strip().rstrip(';');q=(r/'integer_year.sql').read_text().strip().rstrip(';');out=[]
for name,d in [('duplicates',defs),('empty',defs.replace('bright green','blue').replace('green grey','black')),('nan_price',defs.replace('10.00::numeric(15,2)',"'NaN'::numeric(15,2)")),('bc_year',defs.replace("DATE '1994-01-01'","DATE '0001-01-01 BC'")),('null_date',defs.replace("DATE '1994-01-01'","NULL::date"))]:
 s,_,_=harness.sql('WITH '+d+',g AS ('+gold+'),c AS ('+q+') SELECT NOT EXISTS ((SELECT * FROM g EXCEPT ALL SELECT * FROM c) UNION ALL (SELECT * FROM c EXCEPT ALL SELECT * FROM g));');assert s=='t',(name,s);out.append({'case':name,'passed':True})
(r/'semantic_checks.json').write_text(json.dumps(out,indent=2));harness.log('tpch_q9','整数年份5项边界通过：重复明细/同名国家/缺失关联、空、NaN价格、BC年份、NULL日期。适用于TPC-H有限日期域；infinity日期不能直接int转换，未声称适用于任意扩展数据。')
