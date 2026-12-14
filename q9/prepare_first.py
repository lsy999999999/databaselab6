import pathlib,sys,json
LAB=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(LAB/'remaining'));from common import prepare,set_indexes,log
q='tpch_q9';prepare(q,'q9_v1_config',LAB/'q9/base.conf');set_indexes(q,'q9_v1',json.loads((LAB/'q9/indexes_v1.json').read_text()))
p=LAB/'q21/LATEST_BEST.json';d=json.loads(p.read_text());d['local_state']='Shared local database switched to Q9. Q21 official best and saved accepted manifest/catalog are preserved for reproduction.';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
log(q,'Q9首版真实索引准备完成：先不建巨型明细覆盖索引，使用绿色零件、partsupp覆盖及订单日期覆盖索引。')
