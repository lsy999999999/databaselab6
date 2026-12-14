import pathlib,sys,subprocess,time,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from course_api import local_action;from experiment import sql
local_action('r4_cache768_formal_config','/api/v1/config',{'config_text':(root/'round4/buffers768.conf').read_text()})
subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
for i in range(30):
 try:
  s,_,_=sql("SELECT pg_size_bytes(current_setting('shared_buffers'))");assert s==str(768*1024**2);break
 except Exception:
  if i==29:raise
  time.sleep(1)
print('Verified 768 MiB active before formal snapshot',flush=True)
