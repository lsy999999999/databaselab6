import harness,json,sys
p=harness.ROOT/'q17';worker=sys.argv[1]
harness.stage('q17','follow_q17_narrow_w'+worker,json.loads((p/'narrow_indexes.json').read_text()),'narrow_worker'+worker+'.conf')
harness.explain('q17','narrow_worker'+worker,(p/'baseline.sql').read_text())
