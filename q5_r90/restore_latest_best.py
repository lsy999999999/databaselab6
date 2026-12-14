"""Restore the saved officially best Q5 physical design; never submits another score."""
import csv,io,json,pathlib
from decimal import Decimal
from course_api import request,local_action
from experiment import sql
root=pathlib.Path(__file__).resolve().parent
best=json.loads((root/'LATEST_BEST.json').read_text())
draft_file=best['files']['manifest'].replace('_manifest.yaml','_draft.json')
saved=json.loads((root/draft_file).read_text());manifest=saved['manifest']
print(local_action('restore_best_config','/api/v1/config',{'config_text':manifest['config']}),flush=True)
current=request('/api/v1/catalog?database=tpch_sf10',local=True)
target={x['name']:x for x in manifest['indexes']}
existing={x['index_name']:x for x in current['indexes'] if x['index_name'].startswith('idx_2024201568_')}
for name in sorted(existing.keys()-target.keys()):
 print(local_action('restore_drop_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':'DROP INDEX '+name}),flush=True)
for name in sorted(target.keys()-existing.keys()):
 print(local_action('restore_create_'+name,'/api/v1/tuning',{'query_id':'tpch_q5','action':'index','sql':' '.join(target[name]['sql'].split())}),flush=True)
# Current best has no extended statistics. Never silently discard an unexpected best definition.
assert manifest.get('statistics',[])==[]
assert current.get('statistics',[])==[],current.get('statistics')
q=(root/best['files']['sql']).read_text()
result,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV, HEADER TRUE)')
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
assert parse(result)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
snapshot=request('/api/v1/catalog?database=tpch_sf10',local=True)
(root/'restored_best_catalog.json').write_text(json.dumps(snapshot,indent=2))
restored=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snapshot)})
(root/'restored_best_draft.json').write_text(json.dumps(restored,indent=2))
(root/'restored_best_manifest.yaml').write_text(restored['text'])
best['local_state']='Restored officially best index design, configuration and saved rewrite draft; exact Decimal results verified.'
(root/'LATEST_BEST.json').write_text(json.dumps(best,ensure_ascii=False,indent=2)+'\n')
(root/'restored_best_equivalence.json').write_text(json.dumps({'passed':True,'rows':5,'exact_decimal':True,'wall_seconds':wall},indent=2))
print(json.dumps({'restored_best_score':best['official_score'],'correctness':True}),flush=True)
