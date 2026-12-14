import csv,io,json,pathlib,sys
from decimal import Decimal
from course_api import request,local_action
from experiment import sql
root=pathlib.Path(__file__).resolve().parent
q=(root/'candidate_order_bounds.sql').read_text()
print(local_action('cover_bounds_parallel2_final_config','/api/v1/config',{'config_text':(root/'cover_bounds_parallel2.conf').read_text()}),flush=True)
result,wall,_=sql('COPY ('+q.rstrip().rstrip(';')+") TO STDOUT WITH (FORMAT CSV, HEADER TRUE)")
(root/'cover_bounds_parallel2_result.csv').write_text(result+'\n')
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
assert parse(result)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(root/'cover_bounds_parallel2_equivalence.json').write_text(json.dumps({'passed':True,'rows':5,'exact_decimal':True,'query_wall_seconds':wall},indent=2))
print('Exact result check passed',flush=True)
policy=local_action('cover_bounds_parallel2_policy','/api/v1/explain',{'query_id':'tpch_q5','sql':q})
print('Local policy/explain done',flush=True)
snapshot=request('/api/v1/catalog?database=tpch_sf10',local=True)
(root/'cover_bounds_parallel2_catalog.json').write_text(json.dumps(snapshot,indent=2))
draft=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snapshot)})
(root/'cover_bounds_parallel2_draft.json').write_text(json.dumps(draft,indent=2))
text=draft['text']
(root/'cover_bounds_parallel2_manifest.yaml').write_text(text)
validation=request('/api/manifest/validate',{'text':text})
(root/'cover_bounds_parallel2_validation.json').write_text(json.dumps(validation,indent=2))
assert validation.get('valid'),validation
submitted=request('/api/manifest/submit-query',{'text':text,'query_id':'tpch_q5'})
(root/'official_submission_5.json').write_text(json.dumps(submitted,indent=2))
assert submitted.get('accepted'),submitted
assert submitted['task']['manifest_text']==text
print(json.dumps({'accepted':True,'task_id':submitted['task']['task_id'],'status':submitted['task']['status']}),flush=True)
