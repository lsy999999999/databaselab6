import json
import harness

folder = harness.ROOT / 'q21'
harness.stage('q21', 'sprint_q21_include', json.loads((folder / 'include_indexes.json').read_text()), 'include.conf')
for name in ['key_counts', 'saop_ordered']:
    harness.explain('q21', name, (folder / (name + '.sql')).read_text())
