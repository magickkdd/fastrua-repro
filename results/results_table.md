# Results — 基础 Qwen4-35B-A3B + Fast-RUA Harness · LIBERO (seed 0)

模型：本地 llama-server 提供的基础 Qwen4-35B-A3B（OpenAI Chat Completions，非思考模式，32k 上下文，未替换/重启服务，非 Fast-RUA SFT/RL 权重）。评测：Fast-RUA 官方 `rua_harness` 1.5.0，`examples/eval/eval_libero.sh` 复用已有服务模式（Mode B），SAM3 服务本地 18300。

| 任务 | seed | 成功 | 步数/上限 | 决策轮数 | 单轮延迟中位(s) | 单轮P95(s) | 缓存 tokens | prompt tokens | completion tokens | 结束原因 |
|---|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | 0 | ❌ 失败 | 208/220 | 27 | 1.35 | 2.08 | 352056 | 359755 | 2408 | finish |
| libero_object_t0 | 0 | ❌ 失败 | 280/280 | 13 | 1.34 | 7.03 | 128301 | 139873 | 1029 | episode_over |
| libero_goal_t0 | 0 | ❌ 失败 | 250/300 | 23 | 1.5 | 2.55 | 311414 | 320542 | 2206 | finish |
| **合计/总体** | 0 | 0/3 | — | 63 | 1.38 | 2.32 | 791771 | 820170 | 5643 | — |

## 工具调用情况

- `libero_spatial_t0`: {"look": 6, "find": 6, "measure": 10, "things": 5, "state": 8, "to_world": 5, "image": 3, "depth": 3, "home": 1, "camera": 9, "goto": 9, "gripper": 6}
- `libero_object_t0`: {"look": 3, "task": 1, "find": 15, "measure": 6, "camera": 1, "goto": 5, "gripper": 1, "state": 1}
- `libero_goal_t0`: {"look": 7, "task": 1, "find": 4, "measure": 6, "to_pixel": 3, "goto": 33, "state": 5}

## 失败原因

- `libero_spatial_t0`: 三次独立空抓（gripper 闭合为 empty），目标黑碗始终未被抓起，未发生搬运/放置；step 208/220 时模型调用 finish(status=no_budget)。
- `libero_object_t0`: 成功抓起 alphabet soup 并移向 basket，但下降/释放前步数耗尽（280/280，episode_over），未完成放入。
- `libero_goal_t0`: 多次直线上前接近中层抽屉把手时被碰撞/肘部约束阻挡（Move BLOCKED），从未触及或打开抽屉；step 250/300 时模型调用 finish(status=stuck)。

## 行为审查（独立 gpt-6-luna 两遍会话）

- libero_spatial_t0: empty_grasp ×3，总事件 3
- libero_object_t0: placement_or_insertion_failure ×1，总事件 1
- libero_goal_t0: collision_or_unintended_contact ×4，总事件 4
- 3 条视频合计 8 个有帧证据的事件（详见 `review/behavior_review.md`）
