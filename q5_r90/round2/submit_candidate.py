"""Validate exact results, snapshot live state, then submit the unchanged server manifest."""
import csv,io,json,pathlib,sys,argparse,time
from decimal import Decimal
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from course_api import request,local_action
from experiment import sql
p=argparse.ArgumentParser();p.add_argument('attempt',type=int);p.add_argument('name');p.add_argument('query');p.add_argument('--config');p.add_argument('--prepare-only',action='store_true');a=p.parse_args()
assert not (root/f'official_submission_{a.attempt}.json').exists()
q=pathlib.Path(a.query).read_text();name=a.name
if a.config:
 local_action(name+'_config','/api/v1/config',{'config_text':pathlib.Path(a.config).read_text()})
result,wall,_=sql('COPY ('+q.strip().rstrip(';')+') TO STDOUT WITH (FORMAT CSV,HEADER TRUE)')
(root/f'{name}_result.csv').write_text(result+'\n')
def parse(s):return [(r['n_name'].strip(),Decimal(r['revenue'])) for r in csv.DictReader(io.StringIO(s))]
assert parse(result)==parse((root.parent/'q5/final_candidate_result.csv').read_text())
(root/f'{name}_equivalence.json').write_text(json.dumps({'passed':True,'rows':5,'exact_decimal':True,'query_wall_seconds':wall},indent=2))
print('Exact Decimal comparison passed',flush=True)
local_action(name+'_policy','/api/v1/explain',{'query_id':'tpch_q5','sql':q})
snapshot=request('/api/v1/catalog?database=tpch_sf10',local=True)
(root/f'{name}_catalog.json').write_text(json.dumps(snapshot,indent=2))
draft=request('/api/manifest/refresh-from-local',{'query_id':'tpch_q5','rewrite_sql':q,'snapshot_json':json.dumps(snapshot)})
(root/f'{name}_draft.json').write_text(json.dumps(draft,indent=2));manifest=draft['text']
(root/f'{name}_manifest.yaml').write_text(manifest)
validation=request('/api/manifest/validate',{'text':manifest})
(root/f'{name}_validation.json').write_text(json.dumps(validation,indent=2));assert validation.get('valid'),validation
if a.prepare_only:
    print(json.dumps({'prepared':True,'attempt':a.attempt,'manifest':str(root/f'{name}_manifest.yaml')}),flush=True)
    sys.exit(0)
submitted=request('/api/manifest/submit-query',{'text':manifest,'query_id':'tpch_q5'})
rate_event=0
while submitted.get('rate_limited'):
    rate_event+=1
    (root/f'official_submission_{a.attempt}_rate_limited_{rate_event}.json').write_text(json.dumps(submitted,indent=2))
    delay=float(submitted['retry_after_seconds'])+1
    assert 0<=delay<=310,submitted
    print(json.dumps({'waiting_for_platform_cooldown_seconds':delay}),flush=True)
    while delay>0:
        step=min(30,delay);time.sleep(step);delay-=step
    submitted=request('/api/manifest/submit-query',{'text':manifest,'query_id':'tpch_q5'})
(root/f'official_submission_{a.attempt}.json').write_text(json.dumps(submitted,indent=2))
assert submitted.get('accepted'),submitted
assert submitted['task']['manifest_text']==manifest
print(json.dumps({'accepted':True,'task_id':submitted['task']['task_id'],'status':submitted['task']['status']}),flush=True)
