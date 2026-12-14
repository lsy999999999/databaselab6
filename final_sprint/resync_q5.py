"""Rebuild the approved candidate and synchronize the current catalog before submitting."""
import datetime
import json
import harness
from recover import recover

folder = harness.ROOT / 'q5'
rejection = {
    'stage': 'submit-query',
    'accepted': False,
    'valid': False,
    'errors': ['禁止直接手工编辑提交 YAML：请先在前面步骤（② SQL 改写 / ③ 索引调优 / ④ 数据库参数 / ⑤ 统计信息）完成调优，并点击「同步本地状态到提交草稿」自动生成清单后再正式提交。'],
    'source_manifest': 'cover_review_manifest.yaml',
    'cause': 'Saved candidate validated, but the platform draft had since been synchronized to the restored best state.',
    'recorded_at': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
}
(folder / 'saved_manifest_submission_rejection.json').write_text(json.dumps(rejection, ensure_ascii=False, indent=2))
harness.log('tpch_q5', '保存清单validate通过但submit-query拒绝，要求与最近同步状态一致。重建覆盖候选并实时同步后提交，保留旧清单和拒绝记录。')
harness.stage('q5', 'sprint_q5_group_live', json.loads((folder / 'cover_indexes.json').read_text()), 'cover16.conf')
query = (folder / 'cover_direct.sql').read_text()
harness.explain('q5', 'cover_group_live', query)
plan = json.loads((folder / 'cover_group_live.plan.json').read_text())[0]['Plan']
checks = {'cover_index_only_scan': False, 'partial_aggregate_under_gather': False}

def inspect(node, under_gather=False):
    if node['Node Type'] == 'Index Only Scan' and node.get('Index Name') == 'idx_2024201568_q5_line_cover':
        checks['cover_index_only_scan'] = True
    if node['Node Type'] == 'Aggregate' and node.get('Partial Mode') == 'Partial' and under_gather:
        checks['partial_aggregate_under_gather'] = True
        checks['partial_aggregate_strategy'] = node.get('Strategy')
    nested = under_gather or node['Node Type'] in ['Gather', 'Gather Merge']
    for child in node.get('Plans', []):
        inspect(child, nested)

inspect(plan)
assert checks['cover_index_only_scan'] and checks['partial_aggregate_under_gather'], checks
(folder / 'cover_group_live_checks.json').write_text(json.dumps(checks, indent=2))
name = 'sprint_q5_cover_group_live'
snapshot = harness.catalog()
(folder / (name + '_catalog.json')).write_text(json.dumps(snapshot, indent=2))
draft = harness.request('/api/manifest/refresh-from-local', {
    'query_id': 'tpch_q5', 'rewrite_sql': query, 'snapshot_json': json.dumps(snapshot),
})
manifest = draft['text']
(folder / (name + '_draft.json')).write_text(json.dumps(draft, indent=2))
(folder / (name + '_manifest.yaml')).write_text(manifest)
validation = harness.request('/api/manifest/validate', {'text': manifest})
assert validation['valid'], validation
(folder / (name + '_validation.json')).write_text(json.dumps(validation, indent=2))
registry_file = folder / 'candidates.json'
registry = json.loads(registry_file.read_text())
previous = registry['1']
assert previous['name'] == 'sprint_q5_cover_group'
registry['1'] = {
    'name': name, 'sql': 'cover_direct.sql', 'config': 'cover16.conf',
    'catalog': name + '_catalog.json', 'plan_decision': 'PLAN_DECISION.json',
    'previous_rejected_preparation': previous,
    'submission_rejection': 'saved_manifest_submission_rejection.json',
}
registry_file.write_text(json.dumps(registry, indent=2))
harness.log('tpch_q5', '当前覆盖候选已重新EXPLAIN、SHOW及实时catalog签名校验通过，准备原样提交。')
recover('q5', 1)
