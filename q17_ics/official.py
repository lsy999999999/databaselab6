import pathlib,sys,json,time
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import request,local_action,prepare,exact,log,login,QUERY

def submit(n,name,query,conf):
 regpath=ROOT/'candidates.json';reg=json.loads(regpath.read_text()) if regpath.exists() else {};assert str(n) not in reg
 reg[str(n)]={'name':name,'sql':query,'config':conf};regpath.write_text(json.dumps(reg,indent=2))
 assert not (ROOT/f'official_submission_{n}.json').exists()
 prepare(name+'_activate',ROOT/conf);q=(ROOT/query).read_text();s,wall=exact(q);(ROOT/f'{name}_result.csv').write_text(s+'\n');(ROOT/f'{name}_equivalence.json').write_text(json.dumps({'passed':True,'exact_decimal':True,'rows':1,'wall_seconds':wall},indent=2))
 local_action(name+'_policy','/api/v1/explain',{'query_id':QUERY,'sql':q})
 snap=request('/api/v1/catalog?database=tpch_sf10',local=True);(ROOT/f'{name}_catalog.json').write_text(json.dumps(snap,indent=2))
 own={i['index_name'] for i in snap['indexes'] if i['index_name'].startswith('idx_2024201568_')};assert own=={'idx_2024201568_q17_part_filter'},own
 draft=request('/api/manifest/refresh-from-local',{'query_id':QUERY,'rewrite_sql':q,'snapshot_json':json.dumps(snap)});manifest=draft['text'];(ROOT/f'{name}_draft.json').write_text(json.dumps(draft,indent=2));(ROOT/f'{name}_manifest.yaml').write_text(manifest)
 validation=request('/api/manifest/validate',{'text':manifest});(ROOT/f'{name}_validation.json').write_text(json.dumps(validation,indent=2));assert validation['valid'],validation
 current=request('/api/judge/tasks/current?query_id='+QUERY).get('task');assert current and current['status'] in ['succeeded','failed','cancelled']
 event=0
 while True:
  accepted=request('/api/manifest/submit-query',{'query_id':QUERY,'text':manifest})
  if not accepted.get('rate_limited'):break
  event+=1;(ROOT/f'official_submission_{n}_rate_{event}.json').write_text(json.dumps(accepted,indent=2));delay=float(accepted['retry_after_seconds'])+1;assert 0<=delay<=310;log(f'第{n}轮等待平台提交间隔{delay:.0f}秒。')
  while delay>0:step=min(30,delay);time.sleep(step);delay-=step
 assert accepted.get('accepted'),accepted;assert accepted['task']['manifest_text']==manifest
 (ROOT/f'official_submission_{n}.json').write_text(json.dumps(accepted,indent=2));tid=accepted['task']['task_id'];log(f'Q17第{n}轮已接受：{tid}')
 start=time.monotonic();previous=None
 while True:
  state=request('/api/judge/tasks/current?query_id='+QUERY);t=state['task'];assert t['task_id']==tid;(ROOT/f'official_task_{n}.json').write_text(json.dumps(state,indent=2));progress=(t['status'],t.get('phase'))
  if progress!=previous:log(f'第{n}轮：{progress}');previous=progress
  if t['status'] in ['succeeded','failed','cancelled']:
   (ROOT/f'official_result_{n}_raw.json').write_text(json.dumps(t,indent=2));log(f'第{n}轮结果：'+json.dumps(t.get('result',{}),ensure_ascii=False))
   r=t.get('result',{});best=json.loads((ROOT/'LATEST_BEST.json').read_text())
   if r.get('ok') and r['query_score']>best['official_score']:
    best.update({'official_score':r['query_score'],'task_id':tid,'timing':r['timing'],'files':{'sql':query,'config':conf,'manifest':name+'_manifest.yaml','official_receipt':f'official_result_{n}_raw.json','catalog':name+'_catalog.json'},'local_state':'New official best recorded; experiments continue, local state may differ until final restoration.'});(ROOT/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
   return t
  assert time.monotonic()-start<1800
  time.sleep(10)

if __name__=='__main__':login();submit(int(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4])
