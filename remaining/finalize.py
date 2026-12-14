import pathlib,sys,json
ROOT=pathlib.Path(__file__).resolve().parent;LAB=ROOT.parent;sys.path.insert(0,str(ROOT));from common import request,prepare,catalog,set_indexes,log

def finalize(qid,action_name):
 folder=LAB/qid.removeprefix('tpch_');best=json.loads((folder/'LATEST_BEST.json').read_text());assert best['official_score'] is not None
 reg=json.loads((folder/'candidates.json').read_text())
 for n,it in reg.items():
  p=folder/f'official_result_{n}_raw.json';assert p.exists(),n
  t=json.loads(p.read_text());assert t['status'] in ['succeeded','failed','cancelled'];assert t['task_id']==json.loads((folder/f'official_submission_{n}.json').read_text())['task']['task_id']
  r=t.get('result',{})
  if r.get('ok') and r['query_score']>best['official_score']:
   name=it['name'];best.update({'official_score':r['query_score'],'task_id':t['task_id'],'timing':r['timing'],'files':{'sql':it['sql'],'config':it['config'],'manifest':name+'_manifest.yaml','official_receipt':p.name,'catalog':it['catalog']}})
 current=request('/api/judge/tasks/current?query_id='+qid).get('task');assert current and current['status'] in ['succeeded','failed','cancelled']
 prepare(qid,action_name+'_config',folder/best['files']['config']);ref=json.loads((folder/best['files']['catalog']).read_text());ddls=[i['indexdef'].replace(' ON public.',' ON ').replace(' USING btree','') for i in ref['indexes'] if i['index_name'].startswith('idx_2024201568_')];set_indexes(qid,action_name+'_indexes',ddls)
 snap=catalog();index=lambda d:{i['index_name']:i['indexdef'] for i in d['indexes']};assert index(snap)==index(ref);assert not snap.get('statistics')
 q=(folder/best['files']['sql']).read_text();draft=request('/api/manifest/refresh-from-local',{'query_id':qid,'rewrite_sql':q,'snapshot_json':json.dumps(snap)});val=request('/api/manifest/validate',{'text':draft['text']});assert val['valid'],val
 for name,d in [('final_catalog',snap),('final_draft',draft),('final_validation',val)]: (folder/(name+'.json')).write_text(json.dumps(d,indent=2))
 (folder/'final_manifest.yaml').write_text(draft['text']);best['status']='completed_target_reached' if best['official_score']>=93 else 'completed_below_target';best['local_state']='Current local indexes/config and signed platform draft match best accepted official candidate. Correctness confirmed by official reference comparison; no local performance ranking. No pending task for this query.'
 (folder/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n');(folder/'FINAL_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n');checks={'official_correctness':True,'catalog_matches_best':True,'manifest_valid':True,'best_score':best['official_score'],'target93_reached':best['official_score']>=93,'task_id':best['task_id']};(folder/'FINAL_CHECKS.json').write_text(json.dumps(checks,indent=2));log(qid,'最高分版本已保存并同步：'+json.dumps(checks));return best

if __name__=='__main__':finalize(sys.argv[1],sys.argv[2])
