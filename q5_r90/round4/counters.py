import subprocess
CONTAINER='dbqo-pg-2024201568'
def snapshot():
 s=subprocess.check_output(['docker','exec',CONTAINER,'sh','-c','cat /sys/fs/cgroup/io.stat /sys/fs/cgroup/cpu.stat /sys/fs/cgroup/memory.stat /sys/fs/cgroup/memory.events /sys/fs/cgroup/memory.current'],text=True)
 d={'raw':s,'counters':{},'io':{}}
 for line in s.splitlines():
  x=line.split()
  if not x:continue
  if ':' in x[0] and '=' in line:d['io'][x[0]]={k:int(v) for k,v in [y.split('=') for y in x[1:]]}
  elif len(x)==1:d['memory_current']=int(x[0])
  elif len(x)==2:d['counters'][x[0]]=int(x[1])
 return d
def delta(before,after):
 return {'io':{dev:{k:v-before['io'].get(dev,{}).get(k,0) for k,v in vals.items()} for dev,vals in after['io'].items()},'counters':{k:v-before['counters'].get(k,0) for k,v in after['counters'].items()},'memory_before':before.get('memory_current'),'memory_after':after.get('memory_current')}
