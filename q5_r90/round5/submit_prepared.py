import pathlib,sys,json,time
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from course_api import request
attempt=int(sys.argv[1]);name=sys.argv[2];dest=root/f'official_submission_{attempt}.json';assert not dest.exists()
assert json.loads((root/f'{name}_validation.json').read_text()).get('valid')
assert json.loads((root/f'{name}_equivalence.json').read_text()).get('passed')
current=request('/api/judge/tasks/current?query_id=tpch_q5').get('task');assert current['status'] in ['succeeded','failed','cancelled'],current['status']
s=(root/f'{name}_manifest.yaml').read_text();events=0
while True:
 r=request('/api/manifest/submit-query',{'text':s,'query_id':'tpch_q5'})
 if not r.get('rate_limited'):break
 events+=1;(root/f'official_submission_{attempt}_rate_limited_{events}.json').write_text(json.dumps(r,indent=2))
 delay=float(r['retry_after_seconds'])+1;assert 0<=delay<=310
 print(json.dumps({'waiting_for_platform_cooldown_seconds':delay}),flush=True)
 while delay>0:
  step=min(30,delay);time.sleep(step);delay-=step
 dest.write_text(json.dumps(r,indent=2))
dest.write_text(json.dumps(r,indent=2));assert r.get('accepted'),r;assert r['task']['manifest_text']==s
print(json.dumps({'accepted':True,'task_id':r['task']['task_id'],'status':r['task']['status']}),flush=True)
