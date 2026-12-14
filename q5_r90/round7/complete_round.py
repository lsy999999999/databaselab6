import pathlib,sys,subprocess,time
out=pathlib.Path(__file__).resolve().parent;root=out.parent
start=time.monotonic()
while not (root/'official_result_25_raw.json').exists():
 assert time.monotonic()-start<1800
 time.sleep(10)
try:
 subprocess.run([sys.executable,str(out/'exact_line_candidate.py')],check=True)
finally:
 subprocess.run([sys.executable,str(out/'finalize.py')],check=True)
subprocess.run([sys.executable,str(out/'write_report.py')],check=True)
