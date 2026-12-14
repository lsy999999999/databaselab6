import pathlib,json,shutil,re
root=pathlib.Path(__file__).resolve().parent.parent;dest=root/'gemini_tests'
if (dest/'q9/PREVIOUS_BEST.json').exists():
 raise RuntimeError('This experiment directory already contains frozen baselines. Use a new directory for another run.')
for tag,old in [('q5','q5_r90'),('q17','q17_ics'),('q21','q21'),('q9','q9')]:
 r=dest/tag;r.mkdir(exist_ok=True)
 b=json.loads((root/old/'LATEST_BEST.json').read_text());(r/'PREVIOUS_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 m=(root/old/b['files']['manifest']).read_text();ddls=re.findall(r'^      (CREATE INDEX .+)$',m.split('statistics:')[0],re.M);assert ddls
 (r/'baseline_manifest.yaml').write_text(m);(r/'baseline_indexes.json').write_text(json.dumps(ddls,indent=2))
 (r/'baseline.sql').write_text((root/old/b['files']['sql']).read_text());(r/'baseline.conf').write_text((root/old/b['files']['config']).read_text())
 if 'catalog' in b['files']:shutil.copyfile(root/old/b['files']['catalog'],r/'baseline_catalog.json')
 b['files']={'sql':'baseline.sql','config':'baseline.conf','manifest':'baseline_manifest.yaml','catalog':'baseline_catalog.json','official_receipt':str(root/old/b['files']['official_receipt'])}
 b['status']='gemini_validation_in_progress';b['baseline_source']=old
 (r/'LATEST_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 (r/'WORK_LOG_CN.md').write_text('# '+tag.upper()+' Gemini建议实测\n\n原最高分和完整冻结历史保留。新候选只经合规接口提交，云端正确性/5次中位数/建设摊销是判断依据。\n')
p=dest/'q9';s=(p/'baseline.sql').read_text().replace('y.o_year,SUM','y.o_year::numeric AS o_year,SUM').replace('EXTRACT(YEAR FROM o.o_orderdate)',"date_part('year',o.o_orderdate)::int4")
(p/'integer_year.sql').write_text(s)
(p/'cache1g.conf').write_text((p/'baseline.conf').read_text().replace('shared_buffers = 512MB','shared_buffers = 1GB'))
(p/'integer512.conf').write_text((p/'baseline.conf').read_text())
print('Four baseline snapshots preserved; new Q9 candidate prepared.')
