"""Verify every test and restore the highest Q9 configuration in the shared container."""
import sys,harness,pathlib,json,copy,subprocess,hashlib,datetime
R=harness.ROOT;L=harness.LAB
checks={};mapping={'q5':'q5_r90','q17':'q17_ics','q21':'q21','q9':'q9'}
for tag,parent in mapping.items():
 p=R/tag;reg=json.loads((p/'candidates.json').read_text());b=json.loads((p/'LATEST_BEST.json').read_text());attempts=[]
 for n,it in reg.items():
  t=json.loads((p/f'official_result_{n}_raw.json').read_text());a=json.loads((p/f'official_submission_{n}.json').read_text());m=(p/(it['name']+'_manifest.yaml')).read_text()
  assert t['status']=='succeeded' and t['result']['ok'];assert a['accepted'] and a['task']['task_id']==t['task_id'] and a['task']['manifest_text']==m
  assert json.loads((p/(it['name']+'_validation.json')).read_text())['valid']
  attempts.append({'round':n,'task_id':t['task_id'],'score':t['result']['query_score'],'official_correctness':True,'accepted_manifest_matches_saved':True})
 live=harness.request('/api/judge/tasks/current?query_id=tpch_'+tag)['task'];assert live['status']=='succeeded'
 assert b['official_score']==max([json.loads((p/'PREVIOUS_BEST.json').read_text())['official_score']]+[a['score'] for a in attempts])
 manifest=(p/b['files']['manifest']).read_text();v=harness.request('/api/manifest/validate',{'text':manifest});assert v['valid'];(p/'best_manifest_validation.json').write_text(json.dumps(v,indent=2))
 checks[tag]={'best_score':b['official_score'],'all_tests_terminal':True,'attempts':attempts,'best_manifest_valid':True}
# Q9 is last local environment; other best candidates are reproducible saved states.
p=R/'q9';b=json.loads((p/'LATEST_BEST.json').read_text());ref=json.loads((p/b['files']['catalog']).read_text())
ddls=[x['indexdef'] for x in ref['indexes'] if x['index_name'].startswith('idx_2024201568_')]
harness.stage('q9','gem_final_q9_best',ddls,b['files']['config'])
snap=harness.catalog();f=lambda s:{x['index_name']:x['indexdef'] for x in s['indexes']};assert f(snap)==f(ref)
settings=lambda s:{x['name']:(x['setting'],x['unit']) for x in s['settings']}
assert settings(snap)==settings(ref),(settings(snap),settings(ref))
assert not any(x.get('pending_restart') for x in snap['settings'])
q=(p/b['files']['sql']).read_text();d=harness.request('/api/manifest/refresh-from-local',{'query_id':'tpch_q9','rewrite_sql':q,'snapshot_json':json.dumps(snap)});v=harness.request('/api/manifest/validate',{'text':d['text']});assert v['valid']
(p/'final_catalog.json').write_text(json.dumps(snap,indent=2));(p/'final_draft.json').write_text(json.dumps(d,indent=2));(p/'final_manifest.yaml').write_text(d['text']);(p/'final_validation.json').write_text(json.dumps(v,indent=2))
checks['current_local_query']='tpch_q9';checks['q9_catalog_matches_best']=True;checks['q9_all_22_settings_match_best']=True;checks['q9_final_manifest_valid']=True
# Update main pointers and append references without rewriting frozen reports.
subprocess.run([sys.executable,str(R/'sync_best.py')],check=True)
for tag,parent in mapping.items():
 p=R/tag;b=json.loads((p/'LATEST_BEST.json').read_text());b['status']='gemini_tests_completed';b['local_state']='Current local state matches this Q9 best.' if tag=='q9' else 'Shared local state is Q9; this query best is preserved in SQL/config/catalog/accepted manifest.';(p/'LATEST_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2));(p/'FINAL_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 main=L/parent/'LATEST_BEST.json';mb=json.loads(main.read_text());mb['local_state']=b['local_state'];mb['status']='gemini_tests_completed';mb['gemini_test_report']=str(R/'REPORT_CN.md');main.write_text(json.dumps(mb,ensure_ascii=False,indent=2)+'\n')
checks['verified_at']=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat();checks['total_score']=sum(checks[t]['best_score'] for t in mapping)
(R/'FINAL_CHECKS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print(json.dumps(checks,ensure_ascii=False,indent=2))
