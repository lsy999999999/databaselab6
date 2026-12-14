import pathlib,json,sys,csv,io,subprocess,time
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import sql
if (root/'round7/EXTRA_PK_CANDIDATE.json').exists() and not (root/'official_result_27_raw.json').exists():
 subprocess.run([sys.executable,str(root/'round7/submit_pk.py')],check=True)
best=json.loads((root/'LATEST_BEST.json').read_text());reg=json.loads((root/'round7/candidates.json').read_text())
for n,item in reg.items():
 p=root/f'official_result_{n}_raw.json'
 if not p.exists():continue
 t=json.loads(p.read_text());r=t.get('result',{});accepted=json.loads((root/f'official_submission_{n}.json').read_text())
 assert t['task_id']==accepted['task']['task_id']
 assert t['status'] in ['succeeded','failed','cancelled']
 if r.get('ok') and r.get('query_score',0)>best['official_score']:
  name=item['name'];best.update({'official_score':r['query_score'],'task_id':t['task_id'],'completed_at':t['completed_at'],'timing':r['timing'],'files':{'sql':item['sql'],'config':item['config'],'manifest':name+'_manifest.yaml','official_receipt':p.name,'equivalence':name+'_equivalence.json'}})
current=request('/api/judge/tasks/current?query_id=tpch_q5').get('task');assert current['status'] in ['succeeded','failed','cancelled']
conf=(root/best['files']['config']).read_text();local_action('r7_restore_best_config_v2','/api/v1/config',{'config_text':conf})
expected={l.split('=',1)[0].strip():l.split('=',1)[1].strip() for l in conf.splitlines() if '=' in l}
actual,_,_=sql("SELECT current_setting('shared_buffers')")
if actual!=expected['shared_buffers']:
 subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
 for ready in range(30):
  try:
   actual,_,_=sql("SELECT current_setting('shared_buffers')");break
  except Exception:
   if ready==29:raise
   time.sleep(1)
assert actual==expected['shared_buffers']
state,_,_=sql("SELECT json_build_object('shared_buffers',current_setting('shared_buffers'),'maintenance_work_mem',current_setting('maintenance_work_mem'),'max_parallel_workers',current_setting('max_parallel_workers'),'max_parallel_workers_per_gather',current_setting('max_parallel_workers_per_gather'),'enable_parallel_hash',current_setting('enable_parallel_hash'),'jit',current_setting('jit'),'work_mem',current_setting('work_mem'))")
(root/'round7/final_actual_settings.json').write_text(json.dumps(json.loads(state),indent=2))
for k,v in json.loads(state).items():
 if k in expected:assert v==expected[k],(k,v,expected[k])
snap=request('/api/v1/catalog?database=tpch_sf10',local=True)
refpath=root/best['files']['manifest'].replace('_manifest.yaml','_catalog.json')
ref=json.loads(refpath.read_text())
idx=lambda s:{i['index_name']:i['indexdef'] for i in s['indexes'] if i['index_name'].startswith('idx_2024201568_')}
want=idx(ref);have=idx(snap)
for name,ddl in want.items():
 if name not in have:
  local_action('r7_restore_create_v2_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':ddl.replace(' ON public.',' ON ').replace(' USING btree','')})
for name in have.keys()-want.keys():
 local_action('r7_restore_drop_v2_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':'DROP INDEX '+name})
snap=request('/api/v1/catalog?database=tpch_sf10',local=True)
assert idx(snap)==want,(idx(snap),want)
assert not snap.get('statistics')
q=(root/best['files']['sql']).read_text();s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
def parse(v):return [(x['n_name'].strip(),Decimal(x['revenue'])) for x in csv.DictReader(io.StringIO(v))]
assert parse(s)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(root/'round7/final_result.csv').write_text(s+'\n');(root/'round7/final_equivalence.json').write_text(json.dumps({'passed':True,'exact_decimal':True,'rows':5,'wall_seconds':wall},indent=2))
draft=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snap)});val=request('/api/manifest/validate',{'text':draft['text']});assert val.get('valid'),val
for n,d in [('final_catalog',snap),('final_draft',draft),('final_validation',val)]:
 (root/f'round7/{n}.json').write_text(json.dumps(d,indent=2))
(root/'round7/final_manifest.yaml').write_text(draft['text'])
best['target_reached']=best['official_score']>=90
best['status']='round7_completed_target_reached' if best['target_reached'] else 'round7_completed_target_not_reached'
best['local_state']='Round7 complete. Local actual settings (including post-restart cache), selected best indexes and platform draft match highest official candidate; exact Decimal and manifest checks passed. No pending official task.'
(root/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
with (root/'round7/PROGRESS.md').open('a') as f:f.write(f"\n- 最终最高{best['official_score']}，90目标达到：{best['target_reached']}；已同步最佳本机实际参数、最高分索引及平台草稿，精确金额/清单再验证通过，无未完成正式任务。\n")
print(json.dumps({'best_score':best['official_score'],'target_reached':best['target_reached'],'timing':best['timing'],'files':best['files'],'actual_settings':json.loads(state)},ensure_ascii=False),flush=True)
