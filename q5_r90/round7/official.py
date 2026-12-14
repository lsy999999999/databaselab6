import pathlib,sys,json,subprocess,time,datetime,re,zipfile,xml.etree.ElementTree as ET,http.cookiejar,urllib.request,urllib.parse,os
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root));from course_api import request

def log(s):
 print(s,flush=True)
 with (out/'PROGRESS.md').open('a') as f:f.write('\n- '+datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%H:%M:%S')+' '+s+'\n')

def login():
 with zipfile.ZipFile(root.parent/'聊天记录.docx') as z:
  xml=ET.fromstring(z.read('word/document.xml'));s='\n'.join(''.join(p.itertext()) for p in xml.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
 m=re.search(r'账号[：:]\s*(2024201568)\s*密码[：:]\s*(\S+)',s);assert m
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 with opener.open('https://8.136.128.239/login',data=urllib.parse.urlencode({'role':'student','username':m[1],'password':m[2]}).encode(),timeout=40) as r:r.read()
 p=pathlib.Path('/private/tmp/dbqo-course-session.json');fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w') as f:json.dump({c.name:c.value for c in jar},f)
 os.chmod(p,0o600)
 current=request('/api/judge/tasks/current?query_id=tpch_q5')['task'];assert current['status'] in ['succeeded','failed','cancelled'];log('会话恢复；无未结束官方任务。')

def submit(n,name,query,conf):
 registry=out/'candidates.json';reg=json.loads(registry.read_text()) if registry.exists() else {};assert str(n) not in reg
 reg[str(n)]={'name':name,'sql':query,'config':conf};registry.write_text(json.dumps(reg,indent=2))
 assert not (root/f'official_submission_{n}.json').exists()
 subprocess.run([sys.executable,str(root/'round4/prepare_config.py'),name+'_activate',str(root/conf)],check=True)
 subprocess.run([sys.executable,str(root/'round2/submit_candidate.py'),str(n),name,str(root/query)],check=True)
 tid=json.loads((root/f'official_submission_{n}.json').read_text())['task']['task_id'];log(f'第{n}轮已接受：{tid}')
 previous=None;start=time.monotonic()
 while True:
  r=request('/api/judge/tasks/current?query_id=tpch_q5');t=r['task'];assert t['task_id']==tid
  (root/f'official_task_{n}.json').write_text(json.dumps(r,indent=2));state=(t['status'],t.get('phase'))
  if state!=previous:log(f'第{n}轮：{state}');previous=state
  if t['status'] in ['succeeded','failed','cancelled']:
   (root/f'official_result_{n}_raw.json').write_text(json.dumps(t,indent=2));log(f'第{n}轮结果：'+json.dumps(t.get('result',{}),ensure_ascii=False));return t
  assert time.monotonic()-start<1800
  time.sleep(15)

if __name__=='__main__':
 login();submit(int(sys.argv[1]),sys.argv[2],sys.argv[3],sys.argv[4])
