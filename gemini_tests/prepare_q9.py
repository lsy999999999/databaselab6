import harness,json
p=harness.ROOT/'q9'
harness.stage('q9','gem_q9_int1g',json.loads((p/'baseline_indexes.json').read_text()),'cache1g.conf')
harness.explain('q9','integer1g',(p/'integer_year.sql').read_text())
