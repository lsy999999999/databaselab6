import pathlib,sys,json,hashlib,datetime,urllib.request
R=pathlib.Path(__file__).resolve().parent;LAB=R.parent;sys.path.insert(0,str(R))
from common import request,catalog
checks={}
for tag in ['q21','q9']:
 p=LAB/tag;reg=json.loads((p/'candidates.json').read_text());best=json.loads((p/'LATEST_BEST.json').read_text());assert best['official_score']>=93
 attempts=[]
 for n,c in reg.items():
  a=json.loads((p/f'official_submission_{n}.json').read_text());t=json.loads((p/f'official_result_{n}_raw.json').read_text());m=(p/(c['name']+'_manifest.yaml')).read_text()
  assert a['accepted'] and a['task']['manifest_text']==m and a['task']['task_id']==t['task_id']
  assert t['status']=='succeeded' and t['result']['ok']
  assert json.loads((p/(c['name']+'_validation.json')).read_text())['valid']
  assert all((p/c[k]).is_file() for k in ['sql','config','catalog'])
  attempts.append({'round':n,'task_id':t['task_id'],'score':t['result']['query_score'],'correct':True,'accepted_manifest_matches_saved':True})
 assert max(a['score'] for a in attempts)==best['official_score']
 live=request('/api/judge/tasks/current?query_id=tpch_'+tag)['task'];assert live['status']=='succeeded'
 checks[tag]={'best_score':best['official_score'],'target_reached':True,'attempts':attempts,'live_last_task_terminal':True}
# Live local state is Q9 only. Q21 FINAL_* describe its earlier restoration.
snap=catalog();ref=json.loads((LAB/'q9/final_catalog.json').read_text());f=lambda s:{i['index_name']:i['indexdef'] for i in s['indexes']};assert f(snap)==f(ref)
checks['current_local_query']='tpch_q9';checks['q9_catalog_matches_best']=True
assert (LAB/'q9/work128.conf').read_bytes()==(LAB/'q9/round1_cache512_work64.conf').read_bytes()
checks['q9_historical_config_alias_identical']=True
for tag in ['q21','q9']:
 p=LAB/tag;m=(p/'final_manifest.yaml').read_text();assert request('/api/manifest/validate',{'text':m})['valid'];checks[tag]['final_saved_manifest_valid']=True
checks['verified_at']=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
(R/'FINAL_CHECKS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
# Normal student-visible leaderboard, saved for audit; no other students' names printed.
cookies=json.loads(pathlib.Path('/private/tmp/dbqo-course-session.json').read_text());req=urllib.request.Request('https://8.136.128.239/leaderboard',headers={'Cookie':'; '.join(k+'='+v for k,v in cookies.items())})
with urllib.request.urlopen(req,timeout=40) as r: page=r.read()
(R/'final_leaderboard.html').write_bytes(page)
print(json.dumps(checks,ensure_ascii=False,indent=2))
