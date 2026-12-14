import pathlib,sys,json,subprocess,time,datetime,re,zipfile,xml.etree.ElementTree as ET,http.cookiejar,urllib.request,urllib.parse,os
out=pathlib.Path(__file__).resolve().parent;root=out.parent;sys.path.insert(0,str(root))
from course_api import request
PYTHON=sys.executable

def log(s):
 print(s,flush=True)
 with (out/'PROGRESS.md').open('a') as f:f.write('\n- '+datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%H:%M:%S')+' '+s+'\n')

def run(*args):subprocess.run([PYTHON,*map(str,args)],check=True)

def login():
 doc=root.parent/'聊天记录.docx'
 with zipfile.ZipFile(doc) as z:
  xml=ET.fromstring(z.read('word/document.xml'));s='\n'.join(''.join(p.itertext()) for p in xml.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
 m=re.search(r'账号[：:]\s*(2024201568)\s*密码[：:]\s*(\S+)',s)
 assert m,'Credentials could not be located'
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 data=urllib.parse.urlencode({'role':'student','username':m[1],'password':m[2]}).encode()
 with opener.open('https://8.136.128.239/login',data=data,timeout=40) as r:r.read()
 p=pathlib.Path('/private/tmp/dbqo-course-session.json')
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w') as f:json.dump({c.name:c.value for c in jar},f)
 os.chmod(p,0o600)
 t=request('/api/judge/tasks/current?query_id=tpch_q5').get('task')
 assert t and t['status'] in ['succeeded','failed','cancelled']
 log('登录成功；当前没有未完成官方任务。')

login()
run(out/'diagnose32.py')
for n,item in json.loads((out/'candidates.json').read_text()).items():
 n=int(n);name=item['name'];assert not (root/f'official_submission_{n}.json').exists()
 run(root/'round4/prepare_config.py',name+'_activate',root/item['config'])
 log(f'第{n}轮：缓存{item["cache_mb"]}MiB已实际生效，开始精确结果校验和正式提交。')
 run(root/'round2/submit_candidate.py',n,name,root/item['sql'])
 accepted=json.loads((root/f'official_submission_{n}.json').read_text());tid=accepted['task']['task_id']
 log(f'第{n}轮已接受，任务{tid}。')
 start=time.monotonic();previous=None
 while True:
  r=request('/api/judge/tasks/current?query_id=tpch_q5');t=r['task'];assert t['task_id']==tid
  (root/f'official_task_{n}.json').write_text(json.dumps(r,indent=2))
  state=(t['status'],t.get('phase'))
  if state!=previous:log(f'第{n}轮：{state}');previous=state
  if t['status'] in ['succeeded','failed','cancelled']:
   (root/f'official_result_{n}_raw.json').write_text(json.dumps(t,indent=2))
   log(f'第{n}轮完成：'+json.dumps(t.get('result'),ensure_ascii=False));break
  assert time.monotonic()-start<1800,'Official task still pending; inspect before retrying'
  time.sleep(15)
run(out/'finalize.py')
log('全部缓存候选已完成；最高分环境与平台草稿恢复并再次验证。')
