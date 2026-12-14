import pathlib,sys,json,subprocess,time,datetime,re,zipfile,xml.etree.ElementTree as ET,http.cookiejar,urllib.request,urllib.parse,os
ROOT=pathlib.Path(__file__).resolve().parent;LAB=ROOT.parent;sys.path.insert(0,str(ROOT));from course_api import request,local_action;from experiment import sql

def log(qid,s):
 print(qid,s,flush=True)
 folder=LAB/qid.removeprefix('tpch_')
 with (folder/'WORK_LOG_CN.md').open('a') as f:f.write('\n- '+datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')+' '+s+'\n')

def login():
 with zipfile.ZipFile(LAB/'聊天记录.docx') as z:
  x=ET.fromstring(z.read('word/document.xml'));s='\n'.join(''.join(p.itertext()) for p in x.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
 m=re.search(r'账号[：:]\s*(2024201568)\s*密码[：:]\s*(\S+)',s);assert m
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
 with opener.open('https://8.136.128.239/login',data=urllib.parse.urlencode({'role':'student','username':m[1],'password':m[2]}).encode(),timeout=40) as r:r.read()
 p=pathlib.Path('/private/tmp/dbqo-course-session.json');fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w') as f:json.dump({c.name:c.value for c in jar},f)
 os.chmod(p,0o600)
 print('Course login restored.',flush=True)

def prepare(qid,name,conf):
 text=pathlib.Path(conf).read_text();local_action(name,'/api/v1/config',{'config_text':text});values={l.split('=',1)[0].strip():l.split('=',1)[1].strip() for l in text.splitlines() if '=' in l and not l.lstrip().startswith('#')}
 actual,_,_=sql("SELECT current_setting('shared_buffers')")
 if actual!=values['shared_buffers']:
  subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
  for n in range(40):
   try:actual,_,_=sql("SELECT current_setting('shared_buffers')");break
   except Exception:
    if n==39:raise
    time.sleep(1)
 assert actual==values['shared_buffers'],(actual,values)
 keys=','.join("'"+k+"'" for k in values);s,_,_=sql('SELECT json_object_agg(name,current_setting(name)) FROM pg_settings WHERE name IN ('+keys+')');active=json.loads(s)
 for k,v in values.items():assert active[k]==v,(k,active[k],v)
 (ROOT/'actions'/name/'actual_settings.json').write_text(json.dumps(active,indent=2));log(qid,'实际参数已核对：'+json.dumps(active))

def catalog():return request('/api/v1/catalog?database=tpch_sf10',local=True)

def set_indexes(qid,name,ddls):
 # Only user-created indexes; preserve every built-in index and PK.
 before=catalog();folder=LAB/qid.removeprefix('tpch_');(folder/f'{name}_before_catalog.json').write_text(json.dumps(before,indent=2))
 desired={re.search(r'CREATE\s+INDEX\s+(\w+)',ddl,re.I)[1]:ddl for ddl in ddls}
 own={i['index_name']:i for i in before['indexes'] if i['index_name'].startswith('idx_2024201568_')}
 for idx in own.keys()-desired.keys():local_action(name+'_drop_'+idx,'/api/v1/tuning',{'query_id':qid,'action':'index','sql':'DROP INDEX '+idx})
 for idx,ddl in desired.items():
  if idx not in own:local_action(name+'_create_'+idx,'/api/v1/tuning',{'query_id':qid,'action':'index','sql':' '.join(ddl.split()).rstrip(';')})
 after=catalog();assert {i['index_name'] for i in after['indexes'] if i['index_name'].startswith('idx_2024201568_')}==set(desired)
 (folder/f'{name}_catalog.json').write_text(json.dumps(after,indent=2));log(qid,'本机实际学生索引已准备：'+','.join(desired))

if __name__=='__main__':login()
