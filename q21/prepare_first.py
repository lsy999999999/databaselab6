import pathlib,sys,json
LAB=pathlib.Path(__file__).resolve().parent.parent;sys.path.insert(0,str(LAB/'remaining'));from common import prepare,set_indexes,log,catalog
q='tpch_q21';prepare(q,'q21_v1_config',LAB/'q21/base.conf');set_indexes(q,'q21_v1',json.loads((LAB/'q21/indexes_v1.json').read_text()))
for parent in ['q17_ics','q5_r90']:
 p=LAB/parent/'LATEST_BEST.json';d=json.loads(p.read_text());d['local_state']='Shared local container switched to Q21/Q9 at user request; official best and reproduction files preserved. See remaining query work logs.';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
log(q,'首组索引准备完成；不进行本机性能排名，下一步只看预估计划并正式提交。')
