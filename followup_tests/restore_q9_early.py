import harness,json
r=harness.ROOT/'q9';r.mkdir(exist_ok=True);source=harness.LAB/'gemini_tests/q9';best=json.loads((source/'LATEST_BEST.json').read_text());reference=json.loads((source/best['files']['catalog']).read_text());indexes=[x['indexdef'] for x in reference['indexes'] if x['index_name'].startswith('idx_2024201568_')]
(r/'best.conf').write_text((source/best['files']['config']).read_text())
harness.stage('q9','follow_q9_restore_early',indexes,'best.conf')
