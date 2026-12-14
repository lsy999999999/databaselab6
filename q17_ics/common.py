import pathlib,sys,json,subprocess,time,datetime,csv,io,re,zipfile,xml.etree.ElementTree as ET,http.cookiejar,urllib.request,urllib.parse,os
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from course_api import request,local_action
from experiment import sql
QUERY='tpch_q17'

def log(s):
 print(s,flush=True)
 with (ROOT/'WORK_LOG_CN.md').open('a') as f:f.write('\n- '+datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%H:%M:%S')+' '+s+'\n')

def prepare(name,conf):
 text=pathlib.Path(conf).read_text();local_action(name,'/api/v1/config',{'config_text':text})
 expected={l.split('=',1)[0].strip():l.split('=',1)[1].strip() for l in text.splitlines() if '=' in l and not l.lstrip().startswith('#')}
 actual,_,_=sql("SELECT current_setting('shared_buffers')")
 if actual!=expected['shared_buffers']:
  subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
  for n in range(30):
   try:actual,_,_=sql("SELECT current_setting('shared_buffers')");break
   except Exception:
    if n==29:raise
    time.sleep(1)
 assert actual==expected['shared_buffers'],(actual,expected)
 statement="SELECT json_object_agg(name,current_setting(name)) FROM pg_settings WHERE name IN ("+','.join("'"+n+"'" for n in expected)+')'
 s,_,_=sql(statement);active=json.loads(s)
 for n,value in expected.items():assert active[n]==value,(n,active[n],value)
 (ROOT/'actions'/name/'actual_settings.json').write_text(json.dumps(active,indent=2));log('已核对实际参数：'+json.dumps(active,ensure_ascii=False))

def login():
 with zipfile.ZipFile(ROOT.parent/'聊天记录.docx') as z:
  xml=ET.fromstring(z.read('word/document.xml'));s='\n'.join(''.join(p.itertext()) for p in xml.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
 m=re.search(r'账号[：:]\s*(2024201568)\s*密码[：:]\s*(\S+)',s);assert m
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 with opener.open('https://8.136.128.239/login',data=urllib.parse.urlencode({'role':'student','username':m[1],'password':m[2]}).encode(),timeout=40) as r:r.read()
 p=pathlib.Path('/private/tmp/dbqo-course-session.json');fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w') as f:json.dump({c.name:c.value for c in jar},f)
 os.chmod(p,0o600)
 current=request('/api/judge/tasks/current?query_id='+QUERY).get('task');assert current and current['status'] in ['succeeded','failed','cancelled'];log('已登录，Q17没有未结束官方任务。')

def exact(q,settings=None):
 from decimal import Decimal
 s,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)',settings)
 parse=lambda s:[{k:(Decimal(v) if v else None) for k,v in x.items()} for x in csv.DictReader(io.StringIO(s))]
 assert parse(s)==parse((ROOT.parent/'q17/original_result.csv').read_text())
 return s,wall
