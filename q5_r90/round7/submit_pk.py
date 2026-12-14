import pathlib,sys,json,csv,io,subprocess
from decimal import Decimal
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));sys.path.insert(0,str(out))
from experiment import sql
from official import submit,log
q=(out/'exact_line_pk.sql').read_text();s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
parse=lambda s:[(x['n_name'].strip(),Decimal(x['revenue'])) for x in csv.DictReader(io.StringIO(s))]
assert parse(s)==parse((root.parent/'q5/final_candidate_result.csv').read_text());(out/'exact_line_pk_equivalence.json').write_text(json.dumps({'passed':True,'exact_decimal':True,'rows':5,'wall_seconds':wall},indent=2));(out/'exact_line_pk_result.csv').write_text(s+'\n')
s=(out/'check_semantics_with_line.py').read_text().replace("'exact_line']","'exact_line','exact_line_pk']").replace('semantic_boundary_checks_with_line.json','semantic_boundary_checks_with_pk.json');(out/'check_semantics_with_pk.py').write_text(s)
subprocess.run([sys.executable,str(out/'check_semantics_with_pk.py')],check=True)
log('主键精确读取版本：移除由相同主键保证的供应商等式，内置PK索引+并行部分聚合。21项边界与真实Decimal通过，追加第27轮。')
submit(27,'r7_exact_line_pk','round7/exact_line_pk.sql','round7/exact_line.conf')
