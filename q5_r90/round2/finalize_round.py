"""Keep the verified best candidate; restore its draft and record exact local state."""
import pathlib,json,sys,csv,io
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import sql
best=json.loads((root/'LATEST_BEST.json').read_text())
t=json.loads((root/'official_result_8_raw.json').read_text());r=t.get('result',{})
assert t['task_id']==json.loads((root/'official_submission_8.json').read_text())['task']['task_id']
assert t['status'] in ['succeeded','failed','cancelled']
if r.get('ok') and r.get('query_score',0)>best['official_score']:
 best.update({'official_score':r['query_score'],'task_id':t['task_id'],'completed_at':t['completed_at'],'timing':r['timing'],'files':{'sql':'round2/group_nationkey.sql','config':'round2/group_nationkey_jitoff.conf','manifest':'r2_group_nationkey_jitoff_manifest.yaml','official_receipt':'official_result_8_raw.json','equivalence':'r2_group_nationkey_jitoff_equivalence.json'}})
if best['files']['config']!='round2/group_nationkey_jitoff.conf':
 local_action('r2_final_restore_config','/api/v1/config',{'config_text':(root/best['files']['config']).read_text()})
snapshot=request('/api/v1/catalog?database=tpch_sf10',local=True)
expected=json.loads((root/'parallel_dedup_catalog.json').read_text())
idx=lambda x:{i['index_name']:i['indexdef'] for i in x['indexes'] if i['index_name'].startswith('idx_2024201568_')}
assert idx(snapshot)==idx(expected),(idx(snapshot),idx(expected))
assert not snapshot.get('statistics'),snapshot.get('statistics')
q=(root/best['files']['sql']).read_text()
result,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
assert parse(result)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(root/'round2/final_restored_result.csv').write_text(result+'\n')
(root/'round2/final_restored_equivalence.json').write_text(json.dumps({'passed':True,'rows':5,'exact_decimal':True,'wall_seconds':wall},indent=2))
draft=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snapshot)})
validation=request('/api/manifest/validate',{'text':draft['text']});assert validation.get('valid'),validation
for name,data in [('final_restored_catalog',snapshot),('final_restored_draft',draft),('final_restored_validation',validation)]:
 (root/f'round2/{name}.json').write_text(json.dumps(data,indent=2))
(root/'round2/final_restored_manifest.yaml').write_text(draft['text'])
best['target_reached']=best['official_score']>=90
best['status']='round2_completed_target_not_reached' if not best['target_reached'] else 'target_reached'
best['local_state']='Round 2 complete. Local indexes/config and platform draft restored to the highest officially verified candidate; exact Decimal results and manifest validation passed. No official task pending.'
(root/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
v=best['timing'];gap=v['effective_seconds']-2.111559866
with (root/'round2/PROGRESS.md').open('a') as f:
 f.write(f"\n- 第8次正式结果：{r.get('query_score','失败')}，状态{t['status']}；细项见 official_result_8_raw.json。\n- 本轮结束：正式最高 **{best['official_score']}**；有效耗时{v['effective_seconds']:.9f}s，距离90仍差{gap:.9f}s。已恢复该最高分的本地参数、索引和平台草稿，精确金额及清单再校验通过，无待完成云端任务。\n- 所列新路线均已测试或因课程接口限制留下明确拒绝证据；目前没有经验证足以突破90的新方案。保留所有慢版本和失败结果。\n")
print(json.dumps({'best_score':best['official_score'],'target_reached':best['target_reached'],'effective_seconds':v['effective_seconds'],'gap_seconds':gap,'files':best['files']},ensure_ascii=False),flush=True)
