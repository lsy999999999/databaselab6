import pathlib,sys,json,datetime
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import request,QUERY
best=json.loads((ROOT/'LATEST_BEST.json').read_text());assert best['status'].startswith('completed_')
checks=json.loads((ROOT/'FINAL_CHECKS.json').read_text());assert checks['all_official_tasks_completed']
reg=json.loads((ROOT/'candidates.json').read_text());rows=[]
for n,it in reg.items():
 t=json.loads((ROOT/f'official_result_{n}_raw.json').read_text());a=json.loads((ROOT/f'official_submission_{n}.json').read_text());assert t['task_id']==a['task']['task_id'];assert t['status']=='succeeded' and t['result']['ok'];assert a['task']['manifest_text']==(ROOT/f'{it["name"]}_manifest.yaml').read_text();assert json.loads((ROOT/f'{it["name"]}_equivalence.json').read_text())['passed'];assert json.loads((ROOT/f'{it["name"]}_validation.json').read_text())['valid'];rows.append({'attempt':n,'score':t['result']['query_score'],'task_id':t['task_id']})
current=request('/api/judge/tasks/current?query_id='+QUERY)['task'];assert current['status']=='succeeded';assert current['task_id']==rows[-1]['task_id']
snap=request('/api/v1/catalog?database=tpch_sf10',local=True);ref=json.loads((ROOT/'final_catalog.json').read_text());assert snap['config_text']==ref['config_text'];assert snap['indexes']==ref['indexes']
q5=json.loads((ROOT.parent/'q5_r90/LATEST_BEST.json').read_text());assert q5['official_score']==92.67
checks.update({'official_results':rows,'all_correct':True,'accepted_manifests_match_saved':True,'actual_final_settings':json.loads((ROOT/'actions/ics_restore_final_best/actual_settings.json').read_text()),'live_catalog_equal_final_snapshot':True,'q5_official_best_preserved':92.67,'unique_boundary_checks':len(json.loads((ROOT/'semantic_boundary_checks_with_batch.json').read_text()))})
(ROOT/'FINAL_CHECKS.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,ensure_ascii=False),flush=True)
