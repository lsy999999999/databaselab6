import pathlib,json,sys,csv,io
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import sql
best=json.loads((root/'LATEST_BEST.json').read_text())
candidates={9:('r3_supplier_distinct','round3/supplier_distinct.sql','round2/group_nationkey_jitoff.conf'),10:('r3_supplier_initarray','round3/supplier_initarray.sql','round2/group_nationkey_jitoff.conf'),11:('r3_double_workers2','round3/double_initarray.sql','round3/double_workers2.conf'),12:('r3_double_workers1','round3/double_initarray.sql','round2/group_nationkey_jitoff.conf')}
for i,(name,query,conf) in candidates.items():
 p=root/f'official_result_{i}_raw.json'
 if not p.exists():continue
 t=json.loads(p.read_text());r=t.get('result',{})
 assert t['status'] in ['succeeded','failed','cancelled']
 assert t['task_id']==json.loads((root/f'official_submission_{i}.json').read_text())['task']['task_id']
 if r.get('ok') and r.get('query_score',0)>best['official_score']:
  best.update({'official_score':r['query_score'],'task_id':t['task_id'],'completed_at':t['completed_at'],'timing':r['timing'],'files':{'sql':query,'config':conf,'manifest':name+'_manifest.yaml','official_receipt':p.name,'equivalence':name+'_equivalence.json'}})
current=request('/api/judge/tasks/current?query_id=tpch_q5').get('task')
assert current['status'] in ['succeeded','failed','cancelled'],current['status']
local_action('r3_finalize_best_config','/api/v1/config',{'config_text':(root/best['files']['config']).read_text()})
snap=request('/api/v1/catalog?database=tpch_sf10',local=True)
ref=json.loads((root/'parallel_dedup_catalog.json').read_text())
idx=lambda s:{i['index_name']:i['indexdef'] for i in s['indexes'] if i['index_name'].startswith('idx_2024201568_')}
assert idx(snap)==idx(ref)
assert not snap.get('statistics')
q=(root/best['files']['sql']).read_text();result,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
assert parse(result)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(root/'round3/final_result.csv').write_text(result+'\n')
(root/'round3/final_equivalence.json').write_text(json.dumps({'passed':True,'rows':5,'exact_decimal':True,'wall_seconds':wall},indent=2))
draft=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snap)})
validation=request('/api/manifest/validate',{'text':draft['text']});assert validation.get('valid')
for name,data in [('final_catalog',snap),('final_draft',draft),('final_validation',validation)]:
 (root/f'round3/{name}.json').write_text(json.dumps(data,indent=2))
(root/'round3/final_manifest.yaml').write_text(draft['text'])
best['target_reached']=best['official_score']>=90
best['status']='target_reached' if best['target_reached'] else 'round3_completed_target_not_reached'
best['local_state']='Round3 complete: highest officially verified SQL/config, original indexes and platform draft synchronized; exact Decimal result and manifest validation passed. No pending official tasks.'
(root/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
with (root/'round3/PROGRESS.md').open('a') as f:f.write(f"\n- 本轮最终最高{best['official_score']}，目标90是否达到：{best['target_reached']}。本地参数、索引、平台草稿已同步该最佳，精确金额及清单再次通过，无未结束任务。\n")
print(json.dumps({'best_score':best['official_score'],'target_reached':best['target_reached'],'timing':best['timing'],'files':best['files']},ensure_ascii=False),flush=True)
