import argparse,json,pathlib,time
from course_api import request
root=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('attempt',type=int);p.add_argument('--seconds',type=int,default=45);a=p.parse_args()
end=time.monotonic()+a.seconds
previous=None
while True:
 r=request('/api/judge/tasks/current?query_id=tpch_q5');t=r.get('task',r)
 (root/f'official_task_{a.attempt}.json').write_text(json.dumps(r,indent=2))
 state=(t.get('status'),t.get('phase'),t.get('progress_percent'))
 if state!=previous:
  print(json.dumps({k:t.get(k) for k in ['task_id','status','progress_percent','phase','notes','result']},ensure_ascii=False),flush=True);previous=state
 if t.get('status') in ['succeeded','failed','cancelled']:
  (root/f'official_result_{a.attempt}_raw.json').write_text(json.dumps(t,indent=2));break
 if time.monotonic()>=end:break
 time.sleep(min(10,max(0,end-time.monotonic())))
