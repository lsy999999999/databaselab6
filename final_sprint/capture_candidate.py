"""Capture signed live state for later submission while the prior official task finishes."""
import harness,json,sys,pathlib
p=harness.ROOT/sys.argv[1];tag=sys.argv[1];n=sys.argv[2];name=sys.argv[3];query=sys.argv[4];conf=sys.argv[5];qid='tpch_'+tag
assert tag in ['q17','q21','q5'],'Q9 submissions are excluded from this sprint'
regfile=p/'candidates.json';reg=json.loads(regfile.read_text()) if regfile.exists() else {};assert n not in reg
candidate_key=pathlib.Path(query).stem
plan_checks=json.loads((p/'PLAN_CHECKS.json').read_text())
assert plan_checks[candidate_key]['eligible_for_submission'],plan_checks[candidate_key]
semantic_checks=json.loads((p/'semantic_checks.json').read_text())
matching=[check for check in semantic_checks if check['candidate']==candidate_key]
assert matching and all(check['passed'] for check in matching)
q=(p/query).read_text();harness.local_action(name+'_policy','/api/v1/explain',{'query_id':qid,'sql':q});snap=harness.catalog();(p/(name+'_catalog.json')).write_text(json.dumps(snap,indent=2))
d=harness.request('/api/manifest/refresh-from-local',{'query_id':qid,'rewrite_sql':q,'snapshot_json':json.dumps(snap)});(p/(name+'_draft.json')).write_text(json.dumps(d,indent=2));(p/(name+'_manifest.yaml')).write_text(d['text'])
v=harness.request('/api/manifest/validate',{'text':d['text']});(p/(name+'_validation.json')).write_text(json.dumps(v,indent=2));assert v['valid']
reg[n]={'name':name,'sql':query,'config':conf,'catalog':name+'_catalog.json'};regfile.write_text(json.dumps(reg,indent=2));harness.log(qid,'已固定第'+n+'轮真实目录/SQL/参数签名清单，等待上一任务结束及提交冷却；尚未声称已接受。')
