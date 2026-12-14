import pathlib,json,shutil
R=pathlib.Path(__file__).resolve().parent;L=R.parent
for tag in ['q21','q17']:
 p=R/tag;p.mkdir(exist_ok=True)
 if (p/'PREVIOUS_BEST.json').exists():raise RuntimeError('Baseline already frozen')
 b=json.loads((L/'gemini_tests'/tag/'LATEST_BEST.json').read_text());(p/'PREVIOUS_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 files={}
 for key,source in b['files'].items():
  source=pathlib.Path(source)
  if not source.is_absolute():source=L/'gemini_tests'/tag/source
  dest=p/('baseline'+source.suffix if key in ['sql','config','manifest','catalog'] else 'baseline_receipt.json')
  # JSON catalog and receipt need distinct names.
  if key=='catalog':dest=p/'baseline_catalog.json'
  if key=='manifest':dest=p/'baseline_manifest.yaml'
  shutil.copyfile(source,dest);files[key]=dest.name
 b['files']=files;b['status']='followup_in_progress';(p/'LATEST_BEST.json').write_text(json.dumps(b,ensure_ascii=False,indent=2))
 (p/'WORK_LOG_CN.md').write_text('# '+tag.upper()+' 后续控制变量实验\n\n用户授权执行晚查订单状态与窄索引并行对照。原最高分保留，性能以云端官方为准。\n')
# Baseline SQL/config were saved as baseline.sql and baseline.conf.
p=R/'q21'
(p/'late_status.sql').write_text('''SELECT s.s_name,SUM(c.numwait)::bigint AS numwait
FROM (
 SELECT x.l_suppkey,COUNT(*) AS numwait
 FROM (
  SELECT l1.l_orderkey,l1.l_suppkey
  FROM supplier sk JOIN nation n ON n.n_nationkey=sk.s_nationkey
  JOIN lineitem l1 ON l1.l_suppkey=sk.s_suppkey
  WHERE n.n_name='SAUDI ARABIA' AND l1.l_receiptdate>l1.l_commitdate
  AND NOT EXISTS(SELECT 1 FROM lineitem l3 WHERE l3.l_orderkey=l1.l_orderkey
   AND l3.l_suppkey<>l1.l_suppkey AND l3.l_receiptdate>l3.l_commitdate)
  OFFSET 0
 ) x
 JOIN orders o ON o.o_orderkey=x.l_orderkey
 WHERE o.o_orderstatus='F'
 AND EXISTS(SELECT 1 FROM lineitem l2 WHERE l2.l_orderkey=x.l_orderkey
  AND l2.l_suppkey<>x.l_suppkey)
 GROUP BY x.l_suppkey
) c JOIN supplier s ON s.s_suppkey=c.l_suppkey
GROUP BY s.s_name ORDER BY numwait DESC,s.s_name LIMIT 100;
''')
idx=json.loads((L/'gemini_tests/q21/late_indexes.json').read_text())
(p/'with_finished.json').write_text(json.dumps(idx,indent=2));(p/'without_finished.json').write_text(json.dumps([s for s in idx if 'q21_finished' not in s],indent=2))
p=R/'q17';idx=["CREATE INDEX idx_2024201568_q17_part_filter ON part(p_partkey) WHERE p_brand='Brand#23' AND p_container='MED BOX'"]
(p/'narrow_indexes.json').write_text(json.dumps(idx,indent=2))
(p/'narrow_worker1.conf').write_text((p/'baseline.conf').read_text())
(p/'narrow_worker0.conf').write_text((p/'baseline.conf').read_text().replace('max_parallel_workers_per_gather = 1','max_parallel_workers_per_gather = 0'))
print('Q21/Q17 follow-up baselines and candidates saved')
