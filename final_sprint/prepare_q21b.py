import json
import harness

folder = harness.ROOT / 'q21'
first = json.loads((folder / 'official_result_1_raw.json').read_text())
assert first.get('result', {}).get('ok')
assert first['result']['query_score'] < 100, '2B is conditional on 2A staying below 100'
harness.stage('q21', 'sprint_q21_group', json.loads((folder / 'group_indexes.json').read_text()), 'include.conf')
for name in ['group_range2', 'group_range4']:
    harness.explain('q21', name, (folder / (name + '.sql')).read_text())
