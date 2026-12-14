import pathlib,sys,json
out=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(out));from official import login,submit,log
login()
for n,name,q,c in [(23,'r7_keys_nation_group','round7/dedup_keys_nation_group.sql','round6/buffers16.conf'),(24,'r7_keys_ordered','round7/dedup_keys_ordered.sql','round6/buffers16.conf'),(25,'r7_work8','round3/double_initarray.sql','round7/work8.conf')]:
 submit(n,name,q,c)
log('本轮4个官方候选均已完成，等待最终恢复及报告。')
