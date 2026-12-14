import harness,json,sys
variant=sys.argv[1];size=sys.argv[2]
r=harness.ROOT/'q5'
harness.stage('q5','gem_q5_'+variant+'_'+size,json.loads((r/(variant+'_indexes.json')).read_text()),'cache'+size+'.conf')
harness.explain('q5',variant+'_'+size,(r/(variant+'.sql')).read_text())
