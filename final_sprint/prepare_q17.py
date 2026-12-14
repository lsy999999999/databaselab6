import json
import harness

folder = harness.ROOT / 'q17'
harness.stage('q17', 'sprint_q17_range4', json.loads((folder / 'indexes.json').read_text()), 'range.conf')
harness.explain('q17', 'range4_window', (folder / 'range4_window.sql').read_text())
