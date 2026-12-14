# 建索引对照的方法

固定同一个lineitem(orderkey,suppkey)窄索引与同一份SQL，缓存固定1GiB、查询worker1、并行哈希on。

依次测试512MiB维护内存/global worker1，256MiB/global worker1，512MiB/global worker2。

只删除、重建学生自建窄索引，保留课程主键与其他内置索引；若创建失败，先恢复同一索引。每次记录API耗时、容器读写字节、CPU/内存和数据库临时文件计数，重建后再测查询后三次中位数。

本机API墙钟与正式评分的index_build_seconds不同；只有正式回执能决定建设成本是否提分。磁盘I/O计数含后台活动，不能全部归因单条SQL。
