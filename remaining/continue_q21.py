import pathlib,sys,json,time,subprocess
ROOT=pathlib.Path(__file__).resolve().parent;LAB=ROOT.parent;sys.path.insert(0,str(ROOT));from official import submit;from finalize import finalize;from common import log
start=time.monotonic()
while not (LAB/'q21/official_result_2_raw.json').exists():
 assert time.monotonic()-start<3600
 time.sleep(10)
for n,name,conf in [(3,'q21_v3_cache128','cache128.conf'),(4,'q21_v4_cache32','cache32.conf')]:
 best=json.loads((LAB/'q21/LATEST_BEST.json').read_text())
 if best['official_score']>=93:break
 submit('tpch_q21',n,name,'key_counts_join.sql',conf)
best=json.loads((LAB/'q21/LATEST_BEST.json').read_text())
if best['official_score']>=93:
 finalize('tpch_q21','q21_target_restore')
 subprocess.run([sys.executable,str(LAB/'q9/prepare_first.py')],check=True)
 log('tpch_q9','Q21已达93目标并保存最高分，现转入Q9，等待预估计划选择首个正式候选。')
else:log('tpch_q21','四轮后尚未93，需要进一步改索引/SQL；当前索引保持以便继续分析，尚未转Q9。')
