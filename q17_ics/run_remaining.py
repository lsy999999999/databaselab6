import pathlib,sys,time,subprocess
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from official import submit
start=time.monotonic()
while not (ROOT/'official_result_4_raw.json').exists():
 assert time.monotonic()-start<1800
 time.sleep(10)
for n,name,q,c in [(5,'ics_batch_window512','batch_window.sql','cache512_3.conf'),(6,'ics_lateral_window512','lateral_window.sql','cache512_3.conf')]:submit(n,name,q,c)
subprocess.run([sys.executable,str(ROOT/'finalize.py')],check=True)
subprocess.run([sys.executable,str(ROOT/'write_report.py')],check=True)
