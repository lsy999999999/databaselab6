import harness,json
r=harness.ROOT/'q21'
harness.log('tpch_q21','测试Gemini局部索引替换覆盖索引：保持原最佳SQL，移除全量日期覆盖，新增(order,supplier)迟到局部索引；EXISTS预期走内置主键。32MB为原建议第一组，fillfactor已知课程不允许所以省略。')
harness.stage('q21','gem_q21_late32',json.loads((r/'late_indexes.json').read_text()),'late32.conf')
harness.explain('q21','late32',(r/'baseline.sql').read_text())
