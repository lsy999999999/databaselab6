import harness,json
p=harness.ROOT/'q9';b=json.loads((p/'LATEST_BEST.json').read_text());ref=json.loads((p/b['files']['catalog']).read_text());idx=[x['indexdef'] for x in ref['indexes'] if x['index_name'].startswith('idx_2024201568_')]
harness.stage('q9','gem_q9_restore_early',idx,b['files']['config'])
