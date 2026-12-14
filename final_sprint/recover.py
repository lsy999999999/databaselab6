"""Reconcile interrupted submits by exact saved manifest; never blindly resubmit."""
import harness,json,sys,time,urllib.error
from course_api import request
R=harness.ROOT

def read(path):
 for k in range(8):
  try:return request(path,timeout=12)
  except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
   print('Read retry',k+1,type(e).__name__,flush=True)
   if k==7:raise
   time.sleep(8)

def recover(tag,n):
 p=R/tag;reg=json.loads((p/'candidates.json').read_text())[str(n)];manifest=(p/(reg['name']+'_manifest.yaml')).read_text();accfile=p/f'official_submission_{n}.json';qid='tpch_'+tag
 accepted=json.loads(accfile.read_text()) if accfile.exists() else None
 if n>1:
  previous_result=p/f'official_result_{n-1}_raw.json'
  while not previous_result.exists():
   time.sleep(10)
 while accepted is None:
  current=read('/api/judge/tasks/current?query_id='+qid).get('task')
  if current and current.get('manifest_text')==manifest:
   accepted={'accepted':True,'task':current,'recovered_from_exact_manifest':True};break
  if current and current['status'] not in ['succeeded','failed','cancelled']:
   print('Waiting for previous task',current['task_id'],flush=True)
   time.sleep(10)
   continue
  try:acc=request('/api/manifest/submit-query',{'query_id':qid,'text':manifest},timeout=15)
  except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
   harness.log(qid,'提交传输异常，先按已保存清单核对服务器任务，再决定是否重试：'+type(e).__name__);time.sleep(8);continue
  if acc.get('rate_limited'):
   wait=float(acc['retry_after_seconds'])+1;harness.log(qid,'恢复提交等待间隔'+str(wait))
   while wait>0:step=min(30,wait);time.sleep(step);wait-=step
   continue
  assert acc.get('accepted'),acc
  accepted=acc
 accfile.write_text(json.dumps(accepted,indent=2));tid=accepted['task']['task_id'];assert accepted['task']['manifest_text']==manifest
 harness.log(qid,f'恢复核对第{n}轮任务：{tid}')
 prev=None
 while True:
  state=read('/api/judge/tasks/current?query_id='+qid);t=state['task'];assert t['task_id']==tid
  (p/f'official_task_{n}.json').write_text(json.dumps(state,indent=2))
  phase=(t['status'],t.get('phase'))
  if phase!=prev:harness.log(qid,'恢复轮询：'+str(phase));prev=phase
  if t['status'] in ['succeeded','failed','cancelled']:
   (p/f'official_result_{n}_raw.json').write_text(json.dumps(t,indent=2));r=t.get('result',{});harness.log(qid,'结果：'+json.dumps(r,ensure_ascii=False));best=json.loads((p/'LATEST_BEST.json').read_text())
   if r.get('ok') and r['query_score']>best['official_score']:
    best.update({'official_score':r['query_score'],'task_id':tid,'timing':r['timing'],'status':'gemini_test_improved','files':{'sql':reg['sql'],'config':reg['config'],'manifest':reg['name']+'_manifest.yaml','official_receipt':f'official_result_{n}_raw.json','catalog':reg['catalog']},'local_state':'Official best preserved; shared local state may differ.'});(p/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
   return t
  time.sleep(10)
if __name__=='__main__':recover(sys.argv[1],int(sys.argv[2]))
