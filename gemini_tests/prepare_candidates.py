import pathlib,json,re,shutil
R=pathlib.Path(__file__).resolve().parent
attachments=[('/Users/LSY/.codex/attachments/f7960220-a9de-4770-b8d3-0f40c9012a5c/已粘贴的文本.txt','gemini_first.txt'),('/Users/LSY/.codex/attachments/fac9218b-b770-4ded-8dd3-46ab02c1f318/已粘贴的文本.txt','gemini_q21_q5.txt'),('/Users/LSY/.codex/attachments/342954a5-cc19-48c1-9fca-7192e5f407ea/已粘贴的文本.txt','gemini_all_four.txt')]
for src,name in attachments:shutil.copyfile(src,R/name)
p=R/'q21';idx=json.loads((p/'baseline_indexes.json').read_text());idx=[x for x in idx if 'q21_order_cover' not in x];idx.append("CREATE INDEX idx_2024201568_q21_late_order ON lineitem(l_orderkey,l_suppkey) WHERE l_receiptdate > l_commitdate");(p/'late_indexes.json').write_text(json.dumps(idx,indent=2))
for n in [32,64,128]: (p/('late'+str(n)+'.conf')).write_text((p/'baseline.conf').read_text().replace('shared_buffers = 128MB','shared_buffers = '+str(n)+'MB'))
p=R/'q5';text=(R/'gemini_q21_q5.txt').read_text();blocks=re.findall(r'```sql\s*(.*?)```',text,re.S);b1=next(x for x in blocks if x.startswith('SELECT n.n_name'))
(p/'b1.sql').write_text(b1)
(p/'b2.sql').write_text('''SELECT n.n_name,SUM(totals.revenue) AS revenue
FROM (
 SELECT c.c_nationkey,SUM(k.l_extendedprice*(1-k.l_discount)) AS revenue
 FROM supplier s JOIN lineitem k ON k.l_suppkey=s.s_suppkey
 JOIN orders o ON o.o_orderkey=k.l_orderkey
 JOIN customer c ON c.c_custkey=o.o_custkey AND c.c_nationkey=s.s_nationkey
 WHERE s.s_nationkey=ANY(ARRAY(SELECT sn.n_nationkey FROM nation sn JOIN region sr ON sr.r_regionkey=sn.n_regionkey WHERE sr.r_name='ASIA'))
 AND c.c_nationkey=ANY(ARRAY(SELECT cn.n_nationkey FROM nation cn JOIN region cr ON cr.r_regionkey=cn.n_regionkey WHERE cr.r_name='ASIA'))
 AND o.o_orderdate>=DATE '1994-01-01' AND o.o_orderdate<DATE '1995-01-01'
 GROUP BY c.c_nationkey
) totals JOIN nation n ON n.n_nationkey=totals.c_nationkey
GROUP BY n.n_name ORDER BY revenue DESC;
''')
small=[x for x in json.loads((p/'baseline_indexes.json').read_text()) if 'ON lineitem' not in x]
(p/'b1_indexes.json').write_text(json.dumps(small+['CREATE INDEX idx_2024201568_q5_supp_order ON lineitem(l_suppkey,l_orderkey)'],indent=2))
(p/'b2_indexes.json').write_text(json.dumps(small+['CREATE INDEX idx_2024201568_q5_supp_cover ON lineitem(l_suppkey) INCLUDE(l_orderkey,l_extendedprice,l_discount)'],indent=2))
for size in ['32MB','1GB','768MB']:
 (p/('cache'+size+'.conf')).write_text((p/'baseline.conf').read_text().replace('shared_buffers = 16MB','shared_buffers = '+size))
print('All Gemini candidates saved; fillfactor omitted because course already rejects it.')
