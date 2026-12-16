# Fast-RUA 复现 — 扩展评测汇总（基础 Qwen4 vs Fast-RUA-27B-RL 4-bit）

共 20 个 LIBERO 任务运行（2 模型 × 10 任务，seed 0，每任务 1 次）。行为审查仅部分完成：27B 全部 10 个任务两遍完成；基础已完成 5 个任务（libero_spatial_t1、libero_spatial_t2、libero_object_t1、libero_object_t2、libero_goal_t1）两遍审查，其余 5 个（spatial_t0、object_t0、goal_t0、10_t0、10_t1）未审查（本次停止行为审查，不再补做/重审）。

## 基础 Qwen4-35B-A3B (llama-server)

- 任务级成功率: **0/10 (0.0%)** 95% CI [0.0000, 0.2775]
- 耗时 s: min 29.4 / median 56.6 / max 501.2
- 单轮推理延迟 s (任务中位): median 1.475 / P95 7.13
- tokens: prompt 5287139 / completion 30560 / cached 5032714

| 任务 | 成功 | 分数 | 步数/上限 | 决策轮数 | 墙钟 s | 单轮延迟中位 s | 单轮P95 s | 工具+仿真 s | prompt tok | completion tok | cached tok | 结束原因 | 记录目录 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 0 | 208/220 | 27 | 44.5 | 1.35 | 2.08 | 2.5 | 359755 | 2408 | 352056 | finish | libero_spatial_t0_s0-20261216T020202 |
| libero_spatial_t1 | ❌ | 0 | 220/220 | 38 | 69.9 | 1.445 | 2.03 | 3.31 | 586621 | 2921 | 567795 | episode_over | libero_spatial_t1_s0-20261216T150942 |
| libero_spatial_t2 | ❌ | 0 | 220/220 | 26 | 37.4 | 0.91 | 1.86 | 2.56 | 287409 | 1409 | 275024 | episode_over | libero_spatial_t2_s0-20261216T151052 |
| libero_object_t0 | ❌ | 0 | 280/280 | 13 | 29.4 | 1.34 | 7.03 | 2.45 | 139873 | 1029 | 128301 | episode_over | libero_object_t0_s0-20261216T020303 |
| libero_object_t1 | ❌ | 0 | 280/280 | 55 | 140.5 | 1.49 | 7.02 | 2.44 | 1124287 | 5183 | 1050255 | episode_over | libero_object_t1_s0-20261216T151130 |
| libero_object_t2 | ❌ | 0 | 263/280 | 23 | 46.2 | 1.72 | 2.22 | 2.15 | 293752 | 2215 | 286489 | finish | libero_object_t2_s0-20261216T151351 |
| libero_goal_t0 | ❌ | 0 | 250/300 | 23 | 41.4 | 1.5 | 2.55 | 1.88 | 320542 | 2206 | 311414 | finish | libero_goal_t0_s0-20261216T020351 |
| libero_goal_t1 | ❌ | 0 | 300/300 | 36 | 67.0 | 1.46 | 3.49 | 3.72 | 548893 | 3442 | 530044 | episode_over | libero_goal_t1_s0-20261216T151437 |
| libero_10_t0 | ❌ | 0 | 26/520 | 51 | 501.2 | 1.76 | 7.13 | 1.15 | 1099225 | 5951 | 1024796 | gateway_error | libero_10_t0_s0-20261216T151544 |
| libero_10_t1 | ❌ | 0 | 520/520 | 33 | 72.0 | 1.56 | 3.28 | 4.73 | 526782 | 3796 | 506540 | episode_over | libero_10_t1_s0-20261216T152406 |

## Fast-RUA-27B-RL 4-bit (vLLM)

- 任务级成功率: **10/10 (100.0%)** 95% CI [0.7225, 1.0000]
- 耗时 s: min 184.1 / median 218.5 / max 626.8
- 单轮推理延迟 s (任务中位): median 30.18 / P95 52.69
- tokens: prompt 1011363 / completion 8260 / cached 0

| 任务 | 成功 | 分数 | 步数/上限 | 决策轮数 | 墙钟 s | 单轮延迟中位 s | 单轮P95 s | 工具+仿真 s | prompt tok | completion tok | cached tok | 结束原因 | 记录目录 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ✅ | 1 | 136/220 | 5 | 184.1 | 37.04 | 41.0 | 1.88 | 49561 | 540 | 0 | episode_over | libero_spatial_t0_s0-20261216T154428 |
| libero_spatial_t1 | ✅ | 1 | 160/220 | 6 | 187.0 | 27.19 | 43.27 | 1.76 | 64806 | 574 | 0 | episode_over | libero_spatial_t1_s0-20261216T154732 |
| libero_spatial_t2 | ✅ | 1 | 149/220 | 7 | 224.2 | 29.3 | 52.69 | 1.63 | 75647 | 690 | 0 | episode_over | libero_spatial_t2_s0-20261216T155039 |
| libero_object_t0 | ✅ | 1 | 153/280 | 7 | 222.6 | 32.96 | 38.37 | 1.44 | 76082 | 684 | 0 | episode_over | libero_object_t0_s0-20261216T155424 |
| libero_object_t1 | ✅ | 1 | 146/280 | 7 | 214.4 | 29.36 | 39.98 | 1.41 | 76104 | 661 | 0 | episode_over | libero_object_t1_s0-20261216T155807 |
| libero_object_t2 | ✅ | 1 | 145/280 | 8 | 265.0 | 31.19 | 47.52 | 1.47 | 90845 | 831 | 0 | episode_over | libero_object_t2_s0-20261216T160141 |
| libero_goal_t0 | ✅ | 1 | 179/300 | 8 | 198.0 | 20.71 | 49.55 | 1.41 | 85623 | 612 | 0 | episode_over | libero_goal_t0_s0-20261216T160607 |
| libero_goal_t1 | ✅ | 1 | 118/300 | 6 | 194.5 | 29.82 | 42.59 | 1.36 | 64380 | 605 | 0 | episode_over | libero_goal_t1_s0-20261216T160925 |
| libero_10_t0 | ✅ | 1 | 337/520 | 12 | 367.9 | 30.54 | 39.3 | 2.88 | 155933 | 1139 | 0 | episode_over | libero_10_t0_s0-20261216T161239 |
| libero_10_t1 | ✅ | 1 | 487/520 | 18 | 626.8 | 35.85 | 44.23 | 4.34 | 272382 | 1924 | 0 | episode_over | libero_10_t1_s0-20261216T161848 |

## 双模型逐任务对照

| 任务 | 基础成功 | 基础步数 | 基础轮数 | 27B成功 | 27B步数 | 27B轮数 | 27B结束 |
|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 208/220 | 27 | ✅ | 136/220 | 5 | episode_over |
| libero_spatial_t1 | ❌ | 220/220 | 38 | ✅ | 160/220 | 6 | episode_over |
| libero_spatial_t2 | ❌ | 220/220 | 26 | ✅ | 149/220 | 7 | episode_over |
| libero_object_t0 | ❌ | 280/280 | 13 | ✅ | 153/280 | 7 | episode_over |
| libero_object_t1 | ❌ | 280/280 | 55 | ✅ | 146/280 | 7 | episode_over |
| libero_object_t2 | ❌ | 263/280 | 23 | ✅ | 145/280 | 8 | episode_over |
| libero_goal_t0 | ❌ | 250/300 | 23 | ✅ | 179/300 | 8 | episode_over |
| libero_goal_t1 | ❌ | 300/300 | 36 | ✅ | 118/300 | 6 | episode_over |
| libero_10_t0 | ❌ | 26/520 | 51 | ✅ | 337/520 | 12 | episode_over |
| libero_10_t1 | ❌ | 520/520 | 33 | ✅ | 487/520 | 18 | episode_over |

## 行为审查（仅部分任务；已按指示停止，不再补做/重审）

固定事件类别与两遍独立会话审查仅对下列任务完成；未审查任务**无结论**，不生成行为审查结果。

### 基础 Qwen4-35B-A3B (llama-server) — 已审查任务: libero_spatial_t1, libero_spatial_t2, libero_object_t1, libero_object_t2, libero_goal_t1

| 任务 | empty_grasp | drop_or_slip | placement_or_insertion_failure | free_arm_irrelevant_motion | unplanned_handover | collision_or_unintended_contact | other_visible_failure | total |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| libero_spatial_t2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| libero_object_t1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| libero_object_t2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| libero_goal_t1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |

### Fast-RUA-27B-RL 4-bit (vLLM) — 已审查任务: libero_spatial_t0, libero_spatial_t1, libero_spatial_t2, libero_object_t0, libero_object_t1, libero_object_t2, libero_goal_t0, libero_goal_t1, libero_10_t0, libero_10_t1

| 任务 | empty_grasp | drop_or_slip | placement_or_insertion_failure | free_arm_irrelevant_motion | unplanned_handover | collision_or_unintended_contact | other_visible_failure | total |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libero_spatial_t1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| libero_spatial_t2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| libero_object_t0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libero_object_t1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libero_object_t2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libero_goal_t0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libero_goal_t1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| libero_10_t0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 2 |
| libero_10_t1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 |

