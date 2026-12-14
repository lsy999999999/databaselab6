import harness,json
r=harness.ROOT/'q21'
harness.stage('q21','gem_q21_late64',json.loads((r/'late_indexes.json').read_text()),'late64.conf')
harness.explain('q21','late64',(r/'baseline.sql').read_text())
