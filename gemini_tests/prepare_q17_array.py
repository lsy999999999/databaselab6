import harness,json
r=harness.ROOT/'q17'
harness.stage('q17','gem_q17_array768',json.loads((r/'wide_indexes.json').read_text()),'wide768.conf')
harness.explain('q17','array768_submit',(r/'array_sum.sql').read_text())
