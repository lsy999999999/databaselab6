# final_sprint

用户给定起点为Q5 92.67、Q17 93.79、Q21 98.22、Q9 100.00，总384.68。本轮依次检查Q17、Q21 2A/条件性2B、Q5。仅提交满足用户计划检查条件且通过小数据语义核对的候选，性能以官方5次热中位数及建设摊销为准。

历史核对结果已经保存。Q17旧实验使用取模分支，新互补区间不同。Q21已有双键迟到局部索引，新单键INCLUDE组合未正式测过。Q5早期有同类型订单覆盖索引，但最新16MB/JIT off/动态双数组/国家编号直接聚合的组合没有正式测过。Gemini称所有宽索引仅旧SQL测过不准确，另有供应商前导宽覆盖版已正式62.80，索引方向和SQL与本轮不同。

每次切题只清理本人idx_2024201568_*，通过课程接口建立允许的DDL。shared_buffers变化经实际Docker重启，current_setting与SHOW双重核对。实时catalog生成签名，validate后原样submit-query，接受文本逐字核对，冷却以服务器返回为准。Q9不新增提交。

各题PREVIOUS_BEST和baseline文件冻结起点。PLAN_CHECKS.json记录计划是否满足提交条件，semantic_checks.json记录独立边界，*.plan.json及*.nodes.json保存EXPLAIN。每个正式候选单独保存SQL、配置、实际目录、签名清单、校验、接受与最终回执。公共动作原始记录位于../remaining/actions/sprint_*。

Q17四分支窗口与LATERAL的EXPLAIN均为串行Append；enable_parallel_append=on，成本参数均0，估算每分支465至475零件。条件未满足，未提交这两版。四种4/8分支SQL共24项小数据边界通过，包括全部切分边界、负键和int极值、重复、空、NaN、NULL数量。8分支仅准备，不计已执行优化。

Q5覆盖候选满足只读扫描、去自连接/去MAX及Gather内部分聚合，聚合为Sorted GroupAggregate。用户已明确取消HashAggregate前提，当前获准以云端实际得分验证。cover_review_catalog.json、cover_review_manifest.yaml、cover_review_validation.json保存候选的实时生成与校验结果，后续恢复本机不改变这份已固定候选。

为完成已授权的恢复工作，本机先恢复历史最佳Q5。实测发现，已保存候选虽再次validate通过，但恢复最佳环境并同步草稿后，submit-query会拒绝旧清单。因此实际提交入口改为resync_q5.py，重新建立候选、检查计划，再从实时catalog刷新签名、validate并原样提交。旧失败清单与拒绝回执保留。Q9只读核对原任务ID，不创建新评测。

本轮Q5已完成正式评测，89.01未胜92.67。原HashAggregate硬前提已由用户取消。当前完成状态以FINAL_CHECKS.json和REPORT_CN.md为准，早期CHECKPOINT_*保留为用户答复前的历史状态。
