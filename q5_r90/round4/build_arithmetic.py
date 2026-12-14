from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent
base=(root/'round3/double_initarray.sql').read_text()
safe="li.l_discount BETWEEN 0 AND 1 AND li.l_extendedprice <> 'NaN'::numeric"
ival="(li.l_extendedprice * 100)::bigint * (100 - (li.l_discount * 100)::bigint)"
expr=f"CASE WHEN {safe} THEN ({ival})::numeric ELSE li.l_extendedprice * (1 - li.l_discount) * 10000 END"
s=base.replace('MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue',f'MAX({expr}) AS line_revenue').replace('SUM(totals.revenue) AS revenue','SUM(totals.revenue) / 10000.0000 AS revenue')
(p/'fixedpoint_guarded.sql').write_text(s)
s=base.replace('MAX(li.l_extendedprice * (1 - li.l_discount)) AS line_revenue',f'MAX(CASE WHEN {safe} THEN {ival} END) AS line_integer,\n         MAX(CASE WHEN {safe} THEN NULL::numeric ELSE li.l_extendedprice * (1 - li.l_discount) END) AS line_fallback')
s=s.replace('SUM(hits.line_revenue) AS revenue','COALESCE(SUM(hits.line_integer),0) / 10000.0000 + COALESCE(SUM(hits.line_fallback),0) AS revenue')
(p/'fixedpoint_split.sql').write_text(s)
(p/'PROGRESS.md').write_text('''# Q5 第四轮：ICS、缓存与建设成本实测

用户明确要求实际测试。起点官方87.59，目标90。保留原最佳文件，所有改动可恢复。

先测：固定两位小数的精确定点计算（含通用回退），当前SQL共享/私有哈希，768/512/1024MiB缓存分配；随后固定同一索引比较构建配置。

金额与折扣均为numeric(15,2) NOT NULL，但没有折扣值域CHECK，因此不能无保护地假设所有折扣都在[0,1]。整数分支仅用于折扣[0,1]且金额非NaN，金额分最多15位、乘数≤100，乘积<10^17，安全落在int64；其他情况回退原精确numeric公式。最后除10000.0000以确保至少4位小数精度。两种写法均保留原语义。

容器没有现成perf/pidstat；不安装或扩大权限，继续用实际计划及cgroup CPU/I/O计数定位。
''')
