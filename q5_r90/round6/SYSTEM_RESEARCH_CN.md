# Q5：B-tree、课件、CSAPP与论文如何落到实际优化

2026-12-09。本文区分实测证据、系统原理和待验证假设；正式分数见本轮REPORT_CN.md及原始回执。

## 先回答B树

已经使用。PostgreSQL默认CREATE INDEX创建B-tree索引，当前三个新增索引分别是customer(c_nationkey,c_custkey)、lineitem(l_orderkey,l_suppkey)、orders(o_orderkey) INCLUDE(o_custkey) WHERE 1994日期范围。它们分别支持按国家筛客户、按订单找供应商键、仅扫描1994订单且避免读取订单堆表。

这不是“B树从没试过”，而是已比较过同类索引的键顺序、覆盖字段和局部谓词。全价格覆盖、单键INCLUDE、加行号等也已试过，建设摊销和回表量会改变最优选择。B-tree适合这些等值/范围访问，但不能使45.7万次查找免费。

第9章第123页明确区分：B+树存放方式的叶节点是数据块；B+树索引的叶节点是索引项。PostgreSQL本题的B-tree索引与heap分离，建立索引并不自动重排表。索引有序也不保证经过哈希连接/并行Gather后仍严格有序。

## 课件逐项对照

本轮重新按presentation.xml内真实顺序读取用户指定的两个PPTX，共129页和192页，保留原文件路径、SHA256和逐页文字于research/。没有修改课件。

| 来源 | 原理 | 本题对应 | 状态 |
|---|---|---|---|
| 第9章49–64、123页 | 堆、顺序、多表聚簇与B+树存放 | 检查按订单物理相关性；区分索引与堆布局 | 相关性已查；未物理改表 |
| 第9章69页 | 索引比数据小，适合驻留缓冲区 | 只保留订单/供应商键，推迟读取价格 | 已用；索引仍约1.35GB |
| 第9章119–133页 | 平衡、多路树、范围访问 | 三个B-tree与原有主键 | 已用 |
| 第10章25、33、41页 | 索引连接成本包括树查找与回表 | 45.7万次窄索引探查、7.3万次价格读取 | 已定位，仍是主干工作 |
| 第10章32、100页 | 已排序可用归并，未排序要计排序成本 | 有序订单、Merge Join、显式排序/批次 | 历史方案已试，未胜 |
| 第10章34–35页 | 小表建立哈希，需考虑内存容纳 | 共享客户/供应商哈希，预筛缩小集合 | 已用，无哈希溢写 |
| 第10章78–79页 | 选择/投影下推并融合扫描 | 亚洲双侧过滤、窄字段、编号聚合 | 已用 |
| 第10章80页 | 公共子表达式复用须权衡物化成本 | CTE、合格键集物化 | 旧方案可能损失并行，不盲目物化 |
| 第10章120–123页 | 需求驱动与数据驱动算子执行 | 避免中间结果和多余算子交接 | 可从SQL影响；不能直接换执行器 |

课件源：
- `/Applications/数据库概论/第10章 关系查询处理和查询优化.pptx`
- `/Users/LSY/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_hb70uqpc8u4n32_72d1/temp/drag/第9章 关系数据库存储管理.pptx`

## 不是只有一个cache

必须分清三个层次：
1. CPU L1/L2/末级缓存：缓存机器指令与内存数据，粒度是cache line。典型x86课件示例为64B，但不是已测得本机或云端硬件参数。
2. PostgreSQL shared_buffers：缓存数据库页，本题页大小以数据库为准（常规8KiB）。32/16MiB指这一层容量，不是CPU缓存容量。
3. OS页缓存：缓存数据库文件页。PG未命中时，读取仍可能由OS内存提供，而无需SSD读盘。

软件缓存和OS缓存均在主存中，CPU访问两者时都经过硬件缓存；不是简单按“CPU→PG→OS→磁盘”串成四个同质缓存。

CMU 15-213《The Memory Hierarchy》第24–27页讲时间/空间局部性；《Cache Memories》第24–25页讲平均访问成本和优化内层循环，第28–30页讲memory mountain，第40–51页讲blocking。CSAPP第5章讲程序性能，第6章讲存储层次。用户提到的厚书很可能是《深入理解计算机系统》(CSAPP)，此处按该书官方配套课程核对，不声称检查过用户实体书版本。

平均访问成本的简化模型是：命中成本 + 未命中率×未命中额外代价。降低某层未命中率不一定减少总耗时：若命中路径管理、重复复制、另一层的工作集和同步成本改变，也要合计。

| 系统方向 | Q5具体解释 | 实验边界 |
|---|---|---|
| 空间局部性 | 按订单访问邻近叶页/堆页，少读无用字段 | 有序索引与窄索引已用；显式排序不保证划算 |
| 时间局部性/工作集 | 小国家集合和哈希表复用，避免大对象驱逐热数据 | 缓存邻域本轮直接正式测 |
| 分块/批处理 | 一批键共享树路径或数据页，减少逐次调用 | 512键ANY已测更慢；SQL批量不等于向量执行器 |
| TLB/虚拟内存 | 大工作集可能增加地址翻译成本 | 尚无TLB miss计数；不能把pgfault当TLB miss |
| 指令依赖/内存并行度 | B-tree逐层指针追逐形成依赖链；多个独立探查或并行进程可隐藏部分延迟 | 当前1个worker；更多worker可能增加双核竞争 |
| 分支与指令缓存 | 逐元组执行、类型处理与函数调用有成本 | JIT已试；PG JIT不等同HyPer全计划编译 |
| 数值表示 | 精确numeric与固定小数整数的成本不同 | 两种带守卫整数改写已试，未胜；不能用浮点牺牲金额准确性 |
| 同步/共享 | 共享哈希减少重复建设，也引入同步 | 私有哈希正式未胜；未测硬件false sharing，不作归因 |
| 外部排序/建设I/O | 索引建设临时排序与文件写入独立计成本 | 已观察临时读写；官方建设仍约104秒 |
| 优化热点/Amdahl思路 | 先减少大阶段工作，避免精修不足0.1ms的国家数组 | 排序聚合有可测成本，新增hashagg候选；收益须实测 |

## 32MiB最新诊断

本轮在改缓存之前，实际运行3次原最佳查询；原始计划和计数在diagnostics/。第一次5995.692ms，后两次1756.933/1910.156ms。后三次/稳定中位等表述不适用，这里只有两次后续运行。

- 三次容器块设备rbytes/rios增量均0；临时块读写均0；没有direct reclaim或file refault增量。
- 后两次累计PG shared read约230020/230029块（约1.755GiB累计读量），不代表唯一工作集大小，更不代表SSD读取。
- 后两次CPU总时间3.538/3.855秒，约等于2倍查询墙钟；内核CPU1.521/1.770秒。CPU统计含容器后台活动；内核时间不能直接认定为memcpy。
- 实际1个并行worker；三处Index Only Scan的Heap Fetches为0。客户哈希约15872KiB，供应商约1344KiB，各1个batch，无溢写。
- 窄lineitem索引探查456771次，价格索引读取72985次；自连接输出72989行，按主键去重后72985行，只有4条多余输出。去重不能删除，但不是巨量重复爆炸。
- 第2次窄索引节点PG读154918块；价格索引+回表节点读65777块。父子节点计数不能重复相加。
- CPU硬件cache/TLB/分支miss与函数级采样尚无证据。重启后内存记账会变化，不把cgroup的低memory.current误解为整个查询只占几十MB。

结论：这次热运行主要由已有OS缓存供给数据，CPU/页访问管理/数据搬运和算子执行值得关注。不能据此排除冷启动和建设阶段的磁盘成本，也不能确定CPU热点的具体函数。

## 论文阅读与可迁移内容

1. **Predicate Transfer: Efficient Pre-Filtering on Multi-Join Queries，CIDR 2024**。阅读原文，重点第1–4页。将过滤条件跨多个连接传播，用Bloom filter替代昂贵的精确半连接。启发是“过滤到真正能减少后续工作的地方”。我们已有双侧亚洲国家数组；不能声称已实现论文的Bloom传递算法。更大的供应商数组和SQL位图旧方案已试，不能重复包装成新想法。
   https://www.cidrdb.org/cidr2024/papers/p22-yang.pdf
2. **Robust Predicate Transfer with Dynamic Execution，PVLDB 19(6)，2026，1278–1290**。阅读原文，重点第1–2页及后续cascade filter/dynamic pipeline描述。RPT+通过非对称传递减少冗余Bloom构建，以min-max+Bloom结合整块跳过与逐行过滤，并在运行时放弃无效过滤器。实现是DuckDB 1.3.0；其TPC-H几何平均1.17倍不是本题PG17的预期收益。对我们最有用的判断是：新增筛选必须扣除构建、重复扫描与物化成本；日期分散的订单号范围也未必支持有效整块跳过。不能直接安装其引擎替换课程数据库。
   https://www.vldb.org/pvldb/vol19/p1278-qiao.pdf
3. **LeanStore: In-Memory Data Management Beyond Main Memory，ICDE 2018**。阅读原文第1–3页等。指出传统buffer manager每次页访问的映射查找和锁开销，提出pointer swizzling和低成本同步。解释了为何“数据已经在内存里”仍可能慢；它不能证明本题某个函数就是瓶颈，也不能通过改shared_buffers直接实现LeanStore。
   https://db.in.tum.de/~leis/papers/leanstore.pdf
4. **MonetDB/X100: Hyper-Pipelining Query Execution，CIDR 2005**。阅读原文摘要和执行设计部分。向量批处理降低逐元组解释开销，兼顾CPU流水线和中间数据规模。PG课程环境不能换成X100；SQL里拼大数组不等同于底层向量化。
   https://www.cidrdb.org/cidr2005/papers/P19.pdf
5. **Efficiently Compiling Efficient Query Plans for Modern Hardware，PVLDB 2011**。阅读原文第1–2页及设计，保持数据在寄存器、融合算子、LLVM编译，避免迭代器频繁调用。PG的JIT主要优化表达式等部分，不能把打开JIT视为完整复现HyPer；本题编译启动费已实测，当前off更合适。
   https://www.vldb.org/pvldb/vol4/p539-neumann.pdf

CMU/书籍公开来源：
- https://www.cs.cmu.edu/~213/schedule.html
- https://www.cs.cmu.edu/~213/lectures/09-memory-hierarchy.pdf
- https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf
- https://www.cs.cmu.edu/~213/lectures/15-optimization.pdf
- https://csapp.cs.cmu.edu/3e/students.html

本轮公开搜索：Google返回脚本跳转页，Bing请求失败；改用Crossref学术检索及VLDB/CIDR/作者/CMU原站全文，成功取得以上资料。检索不是穷尽所有最新论文。公开文献中的倍数只描述原文实验，不作为本题成绩预测。

## 从分析落地的新实验

- 16/24/48MiB缓存：固定SQL、索引及其余设置，直接官方提交；每次实际重启核对参数、精确Decimal核验、课程清单校验，保留原92.16。
- 减少排序比较：32MiB诊断发现去重前排序约7.3万行；先查看enable_sort=off是否改用哈希聚合，已得到Hashed策略。work_mem=128MB仅看计划仍为Sorted，故没有理由盲目增加工作内存。随后进行会话内基线/哈希聚合交替测量，不改全局缓存实验。只有课程参数接口接受才可正式提交。
- 此处没有声称新的指令级、SIMD、TLB或硬件预取优化已经实现。课堂及论文提供的是定位和构造方案的方法，最终仍以正确性与官方回执判定。

## 本轮完成结果

16MiB正式92.67刷新最佳，24MiB91.85、48MiB89.32未胜。三份清单与此前32MiB除shared_buffers外完全相同；跨节点/跨时段成绩不构成严格硬件因果证明。
哈希聚合本地交替四次2766.487/2135.361/2476.793/2131.433ms（基线/哈希/哈希/基线）；五国Decimal一致，约11MiB、1 batch、无落盘，未建立稳定优势。课程接口随后明确拒绝enable_sort，已保存拒绝回执，未正式提交，也没有绕过。最高分16MiB环境保持。
