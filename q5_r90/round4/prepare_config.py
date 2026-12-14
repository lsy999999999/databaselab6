import pathlib,sys,subprocess,time,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));from course_api import local_action;from experiment import sql
name=sys.argv[1];conf=pathlib.Path(sys.argv[2]).read_text();local_action(name,'/api/v1/config',{'config_text':conf})
expected=[l.split('=',1)[1].strip() for l in conf.splitlines() if l.split('=')[0].strip()=='shared_buffers'][0]
actual,_,_=sql("SELECT current_setting('shared_buffers')")
if actual!=expected:
 subprocess.run(['docker','restart','dbqo-pg-2024201568'],check=True,capture_output=True,text=True,timeout=120)
 for i in range(30):
  try:
   actual,_,_=sql("SELECT current_setting('shared_buffers')");break
  except Exception:
   if i==29:raise
   time.sleep(1)
assert actual==expected,(actual,expected)
print('Verified active cache:',actual,flush=True)
