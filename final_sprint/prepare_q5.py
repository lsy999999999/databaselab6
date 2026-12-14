import json
import harness

folder = harness.ROOT / 'q5'
harness.stage('q5', 'sprint_q5_cover16', json.loads((folder / 'cover_indexes.json').read_text()), 'cover16.conf')
harness.explain('q5', 'cover_direct', (folder / 'cover_direct.sql').read_text())
