import pathlib,json,copy,datetime
import harness
R=harness.ROOT;L=harness.LAB
checks={}
for tag,parent in [('q21','q21'),('q17','q17_ics')]:
 p=R/tag;registry=json.loads((p/'candidates.json').read_text());best=json.loads((p/'LATEST_BEST.json').read_text());attempts=[]
 for n,candidate in registry.items():
  task=json.loads((p/f'official_result_{n}_raw.json').read_text());accepted=json.loads((p/f'official_submission_{n}.json').read_text());manifest=(p/(candidate['name']+'_manifest.yaml')).read_text()
  assert task['status']=='succeeded' and task['result']['ok']
  assert accepted['accepted'] and accepted['task']['task_id']==task['task_id'] and accepted['task']['manifest_text']==manifest
  attempts.append({'round':n,'task_id':task['task_id'],'score':task['result']['query_score'],'correct':True,'accepted_text_matches_saved':True})
 assert best['official_score']==max([json.loads((p/'PREVIOUS_BEST.json').read_text())['official_score']]+[a['score'] for a in attempts])
 live=harness.request('/api/judge/tasks/current?query_id=tpch_'+tag)['task'];assert live['status']=='succeeded'
 validation=harness.request('/api/manifest/validate',{'text':(p/best['files']['manifest']).read_text()});assert validation['valid'];(p/'best_validation.json').write_text(json.dumps(validation,indent=2))
 main=L/parent/'LATEST_BEST.json';old=json.loads(main.read_text())
 if best['official_score']>old['official_score']:
  updated=copy.deepcopy(best)
  updated['files']={key:str(pathlib.Path(value) if pathlib.Path(value).is_absolute() else p/value) for key,value in best['files'].items()}
  updated['previous_official_score']=old['official_score'];old=updated
 old['status']='followup_tests_completed';old['followup_report']=str(R/'REPORT_CN.md');old['local_state']='Shared local database restored to Q9 best. This query best remains saved in its accepted manifest and reproduction files.'
 main.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
 best['status']='followup_tests_completed';best['local_state']=old['local_state'];(p/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2));(p/'FINAL_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
 checks[tag]={'best_score':best['official_score'],'attempts':attempts,'best_manifest_valid':True}
# Restore Q9, the last shared local environment used for day-to-day review.
p=R/'q9';p.mkdir(exist_ok=True)
source=L/'gemini_tests/q9';best=json.loads((source/'LATEST_BEST.json').read_text());reference=json.loads((source/best['files']['catalog']).read_text());ddls=[item['indexdef'] for item in reference['indexes'] if item['index_name'].startswith('idx_2024201568_')]
(p/'best.conf').write_text((source/best['files']['config']).read_text())
harness.stage('q9','follow_final_q9',ddls,'best.conf')
snapshot=harness.catalog();indexes=lambda c:{x['index_name']:x['indexdef'] for x in c['indexes']};settings=lambda c:{x['name']:(x['setting'],x['unit']) for x in c['settings']}
assert indexes(snapshot)==indexes(reference);assert settings(snapshot)==settings(reference);assert not any(x.get('pending_restart') for x in snapshot['settings'])
draft=harness.request('/api/manifest/refresh-from-local',{'query_id':'tpch_q9','rewrite_sql':(source/best['files']['sql']).read_text(),'snapshot_json':json.dumps(snapshot)});validation=harness.request('/api/manifest/validate',{'text':draft['text']});assert validation['valid']
(p/'final_catalog.json').write_text(json.dumps(snapshot,indent=2));(p/'final_draft.json').write_text(json.dumps(draft,indent=2));(p/'final_manifest.yaml').write_text(draft['text'])
checks['local_q9_catalog_and_22_settings_match']=True;checks['q9_manifest_valid']=True;checks['total']=round(192.67+sum(checks[tag]['best_score'] for tag in ['q21','q17']),2);checks['verified_at']=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat();(R/'FINAL_CHECKS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print(json.dumps(checks,ensure_ascii=False,indent=2))
