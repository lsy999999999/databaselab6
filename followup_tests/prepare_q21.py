import harness,json,sys
r=harness.ROOT/'q21';variant=sys.argv[1]
harness.stage('q21','follow_q21_'+variant,json.loads((r/(variant+'.json')).read_text()),'baseline.conf')
harness.explain('q21','late_status_'+variant,(r/'late_status.sql').read_text())
