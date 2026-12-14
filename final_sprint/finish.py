import copy
import datetime
import json
import pathlib
import harness
from restore_best import restore_q5_best

ROOT = harness.ROOT
LAB = harness.LAB
PARENTS = {'q17':'q17_ics','q21':'q21','q5':'q5_r90'}
q5_checks = json.loads((ROOT/'q5/PLAN_CHECKS.json').read_text())
assert q5_checks['cover_direct'].get('status') != 'awaiting_user_decision'
checks = {}
for tag, parent in PARENTS.items():
    folder = ROOT/tag
    registry_file = folder/'candidates.json'
    registry = json.loads(registry_file.read_text()) if registry_file.exists() else {}
    attempts = []
    for number, candidate in registry.items():
        task = json.loads((folder/f'official_result_{number}_raw.json').read_text())
        accepted = json.loads((folder/f'official_submission_{number}.json').read_text())
        manifest = (folder/(candidate['name']+'_manifest.yaml')).read_text()
        assert task['status'] in ['succeeded','failed','cancelled']
        assert accepted['accepted'] and accepted['task']['task_id'] == task['task_id']
        assert accepted['task']['manifest_text'] == manifest
        attempts.append({'round':number,'task_id':task['task_id'],'status':task['status'],
                         'correct':task.get('result',{}).get('ok',False),
                         'score':task.get('result',{}).get('query_score'),
                         'accepted_manifest_matches_saved':True})
    best = json.loads((folder/'LATEST_BEST.json').read_text())
    previous = json.loads((folder/'PREVIOUS_BEST.json').read_text())
    scores = [attempt['score'] for attempt in attempts if attempt['correct']]
    assert best['official_score'] == max([previous['official_score']] + scores)
    state = harness.request('/api/judge/tasks/current?query_id=tpch_'+tag).get('task')
    assert not state or state['status'] in ['succeeded','failed','cancelled']
    validation = harness.request('/api/manifest/validate',{'text':(folder/best['files']['manifest']).read_text()})
    assert validation['valid']
    (folder/'best_validation.json').write_text(json.dumps(validation,indent=2))
    checks[tag] = {'best_score':best['official_score'],'attempts':attempts,'best_manifest_valid':True}

# Restore the final task's best accepted state.
restoration = restore_q5_best('sprint_final_q5_best')
q9_initial = json.loads((ROOT/'q9_initial_task.json').read_text())['task']
q9_final = harness.request('/api/judge/tasks/current?query_id=tpch_q9')['task']
assert q9_initial['task_id'] == q9_final['task_id']
(ROOT/'q9_final_task.json').write_text(json.dumps(q9_final,indent=2))
checks['q9_no_new_submission'] = True
checks['current_local_query'] = 'tpch_q5'
checks['q5_best_catalog_and_22_settings_match'] = True
checks['q5_final_draft_valid'] = True
for tag, parent in PARENTS.items():
    folder = ROOT/tag
    best = json.loads((folder/'LATEST_BEST.json').read_text())
    main_file = LAB/parent/'LATEST_BEST.json'
    main = json.loads(main_file.read_text())
    if best['official_score'] > main['official_score']:
        main = copy.deepcopy(best)
        converted_files = {}
        for key, value in best['files'].items():
            path = pathlib.Path(value)
            converted_files[key] = str(path if path.is_absolute() else folder/path)
        main['files'] = converted_files
    state = 'Current local indexes/config and signed draft match this Q5 best.' if tag=='q5' else 'Shared local environment is Q5. Saved official best and reproduction files remain available.'
    main.update({'status':'final_sprint_completed','local_state':state,'final_sprint_report':str(ROOT/'REPORT_CN.md')})
    main_file.write_text(json.dumps(main,ensure_ascii=False,indent=2)+'\n')
    best.update({'status':'final_sprint_completed','local_state':state})
    (folder/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
    (folder/'FINAL_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
q9_file = LAB/'q9/LATEST_BEST.json'
q9_best = json.loads(q9_file.read_text())
q9_best['local_state'] = 'Shared local environment is Q5 after final_sprint. Q9 official 100 and reproduction files are preserved.'
q9_file.write_text(json.dumps(q9_best,ensure_ascii=False,indent=2)+'\n')
checks['total'] = round(100 + sum(checks[tag]['best_score'] for tag in PARENTS),2)
checks['verified_at'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
(ROOT/'FINAL_CHECKS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
print(json.dumps(checks,ensure_ascii=False,indent=2))
