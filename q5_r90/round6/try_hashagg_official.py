import pathlib,sys,json,subprocess,time
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import sql

def log(s):
 print(s,flush=True)
 with (out/'PROGRESS.md').open('a') as f:f.write('\n- '+s+'\n')

# Start only after the cache runner has finished its verified restoration.
assert '全部缓存候选已完成' in (out/'PROGRESS.md').read_text()
best=json.loads((root/'LATEST_BEST.json').read_text());conf=(root/best['files']['config']).read_text();assert 'enable_sort' not in conf
candidate=conf.rstrip()+'\nenable_sort = off\n';(out/'hashagg.conf').write_text(candidate)
try:local_action('r6_hashagg_activate','/api/v1/config',{'config_text':candidate})
except RuntimeError as e:
 msg=str(e);assert 'enable_sort' in msg,msg
 active,_,_=sql("SELECT current_setting('enable_sort')");assert active=='on',active
 summary='课程接口拒绝enable_sort；会话计划/正确性筛选完成，但不能作为官方配置提交。未绕过，最高分环境保持。'
 (out/'hashagg_policy_result.json').write_text(json.dumps({'accepted':False,'summary':summary,'error':msg,'actual_enable_sort':active},ensure_ascii=False,indent=2));log(summary);sys.exit(0)
active,_,_=sql("SELECT current_setting('enable_sort')");assert active=='off'
(out/'hashagg_policy_result.json').write_text(json.dumps({'accepted':True,'summary':'课程接口接受enable_sort=off；候选送正式第22轮验证。'},ensure_ascii=False,indent=2))
reg=json.loads((out/'candidates.json').read_text());reg['22']={'name':'r6_hashagg','sql':'round3/double_initarray.sql','config':'round6/hashagg.conf'};(out/'candidates.json').write_text(json.dumps(reg,indent=2))
subprocess.run([sys.executable,str(root/'round2/submit_candidate.py'),'22','r6_hashagg',str(root/'round3/double_initarray.sql')],check=True)
tid=json.loads((root/'official_submission_22.json').read_text())['task']['task_id'];log('哈希聚合官方已接受：'+tid)
start=time.monotonic();prev=None
while True:
 r=request('/api/judge/tasks/current?query_id=tpch_q5');t=r['task'];assert t['task_id']==tid
 (root/'official_task_22.json').write_text(json.dumps(r,indent=2))
 state=(t['status'],t.get('phase'))
 if state!=prev:log(str(state));prev=state
 if t['status'] in ['succeeded','failed','cancelled']:
  (root/'official_result_22_raw.json').write_text(json.dumps(t,indent=2));log('哈希聚合结果：'+json.dumps(t.get('result'),ensure_ascii=False));break
 assert time.monotonic()-start<1800
 time.sleep(15)
s=(out/'finalize.py').read_text().replace('r6_restore_best_config','r6_restore_best_after_hash');(out/'finalize_after_hash.py').write_text(s)
subprocess.run([sys.executable,str(out/'finalize_after_hash.py')],check=True)
expected='off' if json.loads((root/'LATEST_BEST.json').read_text())['files']['config']=='round6/hashagg.conf' else 'on'
active,_,_=sql("SELECT current_setting('enable_sort')");assert active==expected,(active,expected)
log('哈希候选结束；已恢复最终最高分，并核对实际enable_sort。')
