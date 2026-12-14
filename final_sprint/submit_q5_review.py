"""Submit the previously captured real Q5 candidate after the user's plan waiver."""
import datetime
import hashlib
import json
import shutil
import harness
from recover import recover

folder = harness.ROOT / 'q5'
decision = {
    'source': 'Direct user reply in this chat',
    'annotation_id': '896d1c97-f319-46ac-b83b-2600e8b01c35',
    'user_instruction': '取消这个前提吧，这个前提有啥用？可以，冲分既可以',
    'effect': 'Permit the prepared Q5 Partial GroupAggregate candidate to be evaluated officially.',
    'recorded_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
}
(folder / 'PLAN_DECISION.json').write_text(json.dumps(decision, ensure_ascii=False, indent=2))
checks_file = folder / 'PLAN_CHECKS.json'
checks = json.loads(checks_file.read_text())
checks['cover_direct'].update({
    'eligible_for_submission': True,
    'status': 'user_authorized_groupaggregate',
    'reason': '用户明确取消HashAggregate前提，允许提交当前Index Only Scan及Gather内Partial GroupAggregate版本，以官方成绩判断。',
})
checks_file.write_text(json.dumps(checks, ensure_ascii=False, indent=2))
semantic = json.loads((folder / 'semantic_checks.json').read_text())
matching_checks = [item for item in semantic if item['candidate'] == 'cover_direct']
assert matching_checks and all(item['passed'] for item in matching_checks)
manifest = (folder / 'cover_review_manifest.yaml').read_text()
validation = harness.request('/api/manifest/validate', {'text': manifest})
assert validation['valid'], validation
parsed = validation['manifest']
assert parsed['rewrites'][0]['query_id'] == 'tpch_q5'
source_query = (folder / 'cover_direct.sql').read_text().strip().rstrip(';')
assert parsed['rewrites'][0]['sql'].strip().rstrip(';') == source_query
def config_values(text):
    values = {}
    for line in text.splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            key, value = line.split('=', 1)
            values[key.strip()] = value.strip()
    return values

assert config_values(parsed['config']) == config_values((folder / 'cover16.conf').read_text())
name = 'sprint_q5_cover_group'
registry_file = folder / 'candidates.json'
registry = json.loads(registry_file.read_text()) if registry_file.exists() else {}
if '1' not in registry:
    shutil.copyfile(folder / 'cover_review_catalog.json', folder / (name + '_catalog.json'))
    (folder / (name + '_manifest.yaml')).write_text(manifest)
    (folder / (name + '_validation.json')).write_text(json.dumps(validation, indent=2))
    registry['1'] = {
        'name': name, 'sql': 'cover_direct.sql', 'config': 'cover16.conf',
        'catalog': name + '_catalog.json',
        'source_manifest': 'cover_review_manifest.yaml',
        'source_catalog': 'cover_review_catalog.json',
        'source_manifest_sha256': hashlib.sha256(manifest.encode()).hexdigest(),
        'plan_decision': 'PLAN_DECISION.json',
    }
    registry_file.write_text(json.dumps(registry, indent=2))
else:
    assert registry['1']['name'] == name
    assert (folder / (name + '_manifest.yaml')).read_text() == manifest
harness.log('tpch_q5', '用户已取消HashAggregate前提。复用此前真实覆盖索引目录生成的签名清单，重新validate通过并原样提交；该候选使用并行Partial GroupAggregate。')
recover('q5', 1)
