# P1D seed0 结果表

| 任务 | 严格成功 | 结束状态 | 步数 | 轮数 |
|------|-----------|----------|------|------|
| libero_spatial_t0 | 否 | finish | 178 | 23 |
| libero_spatial_t1 | 是 | episode_over | 138 | 6 |
| libero_spatial_t2 | 否 | finish | 186 | 18 |
| libero_object_t0 | 否 | episode_over | 280 | 9 |
| libero_object_t1 | 否 | episode_over | 280 | 14 |
| libero_object_t2 | 否 | episode_over | 280 | 16 |
| libero_goal_t0 | 否 | finish | 297 | 27 |
| libero_goal_t1 | 是 | episode_over | 127 | 7 |
| libero_10_t0 | 否 | finish | 508 | 36 |
| libero_10_t1 | 否 | turn_limit | 18 | 60 |

**seed0 严格成功**: 2/10
**seed0 有效率**: 10/10

**当前版本**: p1d-v54-pick-place-success-gate
**已记录迭代版本**: 20 次 (v0 至 v54)

**备注**: 2/10 严格成功 (spatial_t1, goal_t1)，6/10 有效运行。其余任务因预算耗尽、感知歧义或容器放置检测失效而失败。
