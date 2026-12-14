import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from common import request,prepare,exact,log,QUERY
best=json.loads((ROOT/'LATEST_BEST.json').read_text());reg=json.loads((ROOT/'candidates.json').read_text())
for n,item in reg.items():
 p=ROOT/f'official_result_{n}_raw.json';assert p.exists(),(n,'still pending')
 t=json.loads(p.read_text());acc=json.loads((ROOT/f'official_submission_{n}.json').read_text());assert t['task_id']==acc['task']['task_id'];assert t['status'] in ['succeeded','failed','cancelled'];r=t.get('result',{})
 if r.get('ok') and r['query_score']>best['official_score']:
  name=item['name'];best.update({'official_score':r['query_score'],'task_id':t['task_id'],'timing':r['timing'],'files':{'sql':item['sql'],'config':item['config'],'manifest':name+'_manifest.yaml','official_receipt':p.name,'catalog':name+'_catalog.json'}})
current=request('/api/judge/tasks/current?query_id='+QUERY)['task'];assert current['status'] in ['succeeded','failed','cancelled']
prepare('ics_restore_final_best',ROOT/best['files']['config'])
snap=request('/api/v1/catalog?database=tpch_sf10',local=True);ref=json.loads((ROOT/best['files']['catalog']).read_text());idx=lambda s:{i['index_name']:i['indexdef'] for i in s['indexes'] if i['index_name'].startswith('idx_2024201568_')};assert idx(snap)==idx(ref),(idx(snap),idx(ref));assert not snap.get('statistics')
q=(ROOT/best['files']['sql']).read_text();s,wall=exact(q);(ROOT/'final_result.csv').write_text(s+'\n')
draft=request('/api/manifest/refresh-from-local',{'query_id':QUERY,'rewrite_sql':q,'snapshot_json':json.dumps(snap)});validation=request('/api/manifest/validate',{'text':draft['text']});assert validation['valid'],validation
(ROOT/'final_manifest.yaml').write_text(draft['text'])
for name,d in [('final_catalog',snap),('final_draft',draft),('final_validation',validation)]: (ROOT/(name+'.json')).write_text(json.dumps(d,indent=2))
best['status']='completed_improved' if best['official_score']>91.91 else 'completed_no_improvement';best['local_state']='Local actual settings, Q17 partial index and platform draft match highest official Q17 version; exact Decimal and manifest checks passed. No pending official Q17 task. Q5 saved best remains92.67, shared local database now serves Q17.'
(ROOT/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n');(ROOT/'FINAL_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
checks={'all_official_tasks_completed':True,'restored_best_score':best['official_score'],'exact_decimal':True,'manifest_valid':True,'student_indexes_equal_best_catalog':True,'result_wall_seconds':wall,'latest_task_id':current['task_id']};(ROOT/'FINAL_CHECKS.json').write_text(json.dumps(checks,indent=2));log('已恢复最终最高分：'+json.dumps(best,ensure_ascii=False))
