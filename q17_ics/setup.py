import pathlib,json,sys
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import request,local_action,prepare,log
cat=request('/api/v1/catalog?database=tpch_sf10',local=True);(ROOT/'before_q17_catalog.json').write_text(json.dumps(cat,indent=2))
assert all(not i['index_name'].startswith('idx_2024201568_q17') for i in cat['indexes'])
log('Q5当前目录与官方92.67复现文件已保存；切换共享本机环境到Q17。')
local_action('ics_part_filter_create_v2','/api/v1/tuning',{'query_id':'tpch_q17','action':'index','sql':' '.join((ROOT.parent/'q17/candidate_indexes.sql').read_text().split()).rstrip(';')})
for i in cat['indexes']:
 name=i['index_name']
 if name.startswith('idx_2024201568_q5_'):
  local_action('ics_drop_'+name,'/api/v1/tuning',{'query_id':'tpch_q17','action':'index','sql':'DROP INDEX '+name})
conf=(ROOT.parent/'q17/final.conf').read_text()+'\nmax_parallel_workers = 2\n';(ROOT/'baseline.conf').write_text(conf)
prepare('ics_restore_q17_start',ROOT/'baseline.conf')
cat=request('/api/v1/catalog?database=tpch_sf10',local=True);(ROOT/'baseline_catalog.json').write_text(json.dumps(cat,indent=2))
assert {i['index_name'] for i in cat['indexes'] if i['index_name'].startswith('idx_2024201568_')}=={'idx_2024201568_q17_part_filter'}
q5=ROOT.parent/'q5_r90/LATEST_BEST.json';d=json.loads(q5.read_text());d['local_state']='Shared local database switched to Q17 re-optimization at user request. Q5 official best 92.67 and saved SQL/config/catalog/manifest remain preserved; local Q5 indexes removed for isolated Q17 setup.';q5.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
log('Q17原小索引和参数已恢复；课程内置索引保持，无额外统计，Q5官方成绩/复现材料保留。')
