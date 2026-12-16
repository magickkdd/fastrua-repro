# 行为审查（部分完成，已停止）

按用户指示于 2026-12-16 停止行为审查；仅保留已完成两遍审查的结果，未审查任务无结论、不补做/不重审。27B 全部 10 任务完成；基础完成 5 任务（spatial_t1/t2, object_t1/t2, goal_t1），其余 5 任务未审查。

## 基础 Qwen4-35B-A3B (llama-server)

已审查: libero_spatial_t1, libero_spatial_t2, libero_object_t1, libero_object_t2, libero_goal_t1

| 任务 | empty_grasp | drop_or_slip | placement_or_insertion_failure | free_arm_irrelevant_motion | unplanned_handover | collision_or_unintended_contact | other_visible_failure | total |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | 未审查 |  |  |  |  |  |  |  |
| libero_spatial_t1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| libero_spatial_t2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| libero_object_t0 | 未审查 |  |  |  |  |  |  |  |
| libero_object_t1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| libero_object_t2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 |
| libero_goal_t0 | 未审查 |  |  |  |  |  |  |  |
| libero_goal_t1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| libero_10_t0 | 未审查 |  |  |  |  |  |  |  |
| libero_10_t1 | 未审查 |  |  |  |  |  |  |  |

## Fast-RUA-27B-RL 4-bit (vLLM)

已审查: libero_spatial_t0, libero_spatial_t1, libero_spatial_t2, libero_object_t0, libero_object_t1, libero_object_t2, libero_goal_t0, libero_goal_t1, libero_10_t0, libero_10_t1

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

