import pathlib,sys,json,time
ROOT=pathlib.Path(__file__).resolve().parent;LAB=ROOT.parent;sys.path.insert(0,str(ROOT));from common import request,local_action,prepare,catalog,log,login

def submit(qid,n,name,query,conf,apply_config=True):
 folder=LAB/qid.removeprefix('tpch_');regpath=folder/'candidates.json';reg=json.loads(regpath.read_text()) if regpath.exists() else {};assert str(n) not in reg
 assert not (folder/f'official_submission_{n}.json').exists()
 q=(folder/query).read_text()
 if apply_config:prepare(qid,name+'_config',folder/conf)
 # Rule-only EXPLAIN and signed live catalog; full performance/correctness is evaluated officially.
 local_action(name+'_policy','/api/v1/explain',{'query_id':qid,'sql':q})
 snap=catalog();(folder/f'{name}_catalog.json').write_text(json.dumps(snap,indent=2))
 reg[str(n)]={'name':name,'sql':query,'config':conf,'catalog':name+'_catalog.json'};regpath.write_text(json.dumps(reg,indent=2))
 draft=request('/api/manifest/refresh-from-local',{'query_id':qid,'rewrite_sql':q,'snapshot_json':json.dumps(snap)});manifest=draft['text'];(folder/f'{name}_draft.json').write_text(json.dumps(draft,indent=2));(folder/f'{name}_manifest.yaml').write_text(manifest)
 val=request('/api/manifest/validate',{'text':manifest});(folder/f'{name}_validation.json').write_text(json.dumps(val,indent=2));assert val['valid'],val
 current=request('/api/judge/tasks/current?query_id='+qid).get('task');assert not current or current['status'] in ['succeeded','failed','cancelled'],current
 event=0
 while True:
  acc=request('/api/manifest/submit-query',{'query_id':qid,'text':manifest})
  if not acc.get('rate_limited'):break
  event+=1;(folder/f'official_submission_{n}_rate{event}.json').write_text(json.dumps(acc,indent=2));delay=float(acc['retry_after_seconds'])+1;assert 0<=delay<=310;log(qid,f'第{n}轮等待提交间隔{delay:.0f}s')
  while delay>0:step=min(30,delay);time.sleep(step);delay-=step
 (folder/f'official_submission_{n}.json').write_text(json.dumps(acc,indent=2));assert acc.get('accepted'),acc;assert acc['task']['manifest_text']==manifest;tid=acc['task']['task_id'];log(qid,f'第{n}轮已接受：{tid}')
 start=time.monotonic();previous=None
 while True:
  state=request('/api/judge/tasks/current?query_id='+qid);t=state['task'];assert t['task_id']==tid;(folder/f'official_task_{n}.json').write_text(json.dumps(state,indent=2));progress=(t['status'],t.get('phase'))
  if progress!=previous:log(qid,f'第{n}轮：{progress}');previous=progress
  if t['status'] in ['succeeded','failed','cancelled']:
   (folder/f'official_result_{n}_raw.json').write_text(json.dumps(t,indent=2));r=t.get('result',{});log(qid,f'第{n}轮结果：'+json.dumps(r,ensure_ascii=False));best=json.loads((folder/'LATEST_BEST.json').read_text())
   if r.get('ok') and (best['official_score'] is None or r['query_score']>best['official_score']):
    best.update({'official_score':r['query_score'],'task_id':tid,'timing':r['timing'],'status':'target_reached' if r['query_score']>=93 else 'in_progress','files':{'sql':query,'config':conf,'manifest':name+'_manifest.yaml','official_receipt':f'official_result_{n}_raw.json','catalog':name+'_catalog.json'},'local_state':'Official best saved; experiments may continue. Final local restoration pending.'});(folder/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
   return t
  assert time.monotonic()-start<3600
  time.sleep(10)

if __name__=='__main__':login();submit(sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5])
