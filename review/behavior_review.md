# Behavior Review — 基础 Qwen4-35B-A3B + Fast-RUA Harness (LIBERO, 3 tasks, seed 0)

独立会话复评（gpt-6-luna，provider=spacetime，wire_api=responses，reasoning_effort=medium）。两遍均为全新无状态会话（不继承主执行 Agent 上下文；未提供主 Agent 自我总结或 finish 结论）。第一遍逐事件记录，第二遍全新会话按视频帧证据独立复核计数；无帧证据的事件已删除，证据不足者列入 uncertain 且不计入总数。

输入：每个任务的完整视频、按时间戳抽取的帧序列（每 5 s 固定间隔 + 每个动作前/后关键帧）、完整动作/决策日志（Python 单元代码/输出/步数、模型回复与耗时）以及任务定义与成功判据。

## 每任务事件计数

| 任务(video) | empty_grasp | drop_or_slip | placement/insertion_failure | free_arm_irrelevant_motion | unplanned_handover | collision/unintended_contact | other_visible_failure | 总事件数 |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| libero_object_t0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| libero_goal_t0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 4 |
| **合计（3 条视频）** | 3 | 0 | 1 | 0 | 0 | 4 | 0 | 8 |

> 仅统计这 3 条实际录制视频中可见且有帧证据的事件，不外推到完整评测集。

## 逐视频事件与证据

### libero_spatial_t0

- 视频: `eval_libero/libero_spatial_t0_s0-20261216T020202/video.mp4` (sha256 `c99255ca197a641e…`)
- 指令: Pick the akita black bowl between the plate and the ramekin and place it on the plate
- 运行结果: success=False · step 208/220 · turns 27
- 过程总结: 机器人对目标黑碗进行了三次有视频和日志证据的独立空抓尝试，碗始终留在桌面上，未发生抓取、搬运或放置。
- 计数: `empty_grasp`=3 · total=3

| # | 时间(s) | 类别 | 帧范围 | 证据帧路径 | 描述 | 日志依据 |
|---|---|---|---|---|---|---|
| 1 | 49.3–51.3 | `empty_grasp` | F46..F47 | `frames/libero_spatial_t0/046_t049.3.jpg`<br>`frames/libero_spatial_t0/047_t051.3.jpg` | 夹爪下降至目标黑碗位置并闭合，但视频中碗仍留在桌面上，夹爪未抓住目标，随后夹爪在空载状态下抬升。 | cell 20, steps 54->76: robot.gripper('close') returned 'closed fully (empty - unless it is something thin: check a picture)'; final state reported 'gripper closed fully (empty, or something thin)'. |
| 2 | 56.5–58.5 | `empty_grasp` | F53..F55 | `frames/libero_spatial_t0/053_t056.5.jpg`<br>`frames/libero_spatial_t0/054_t057.5.jpg`<br>`frames/libero_spatial_t0/055_t058.5.jpg` | 夹爪再次下降到碗处并闭合，视频显示目标碗仍在桌面上，未被夹爪抓取，构成一次独立的再次空抓。 | cell 23, steps 108->128: robot.gripper('close') followed by state 'gripper closed fully (empty, or something thin)'. |
| 3 | 63.7–65.7 | `empty_grasp` | F61..F62 | `frames/libero_spatial_t0/061_t063.7.jpg`<br>`frames/libero_spatial_t0/062_t065.7.jpg` | 夹爪第三次下降并闭合，视频显示目标碗依旧位于桌面且未被夹起，构成第三次独立空抓。 | cell 26, steps 162->208: robot.gripper('close') returned 'closed fully (empty - unless it is something thin: check a picture)'; final state reported 'gripper closed fully (empty, or something thin)'. |

### libero_object_t0

- 视频: `eval_libero/libero_object_t0_s0-20261216T020303/video.mp4` (sha256 `ac02ff9b26c132bb…`)
- 指令: Pick the alphabet soup and place it in the basket
- 运行结果: success=False · step 280/280 · turns 13
- 过程总结: 机械臂成功抓取汤罐并将其移动至篮筐上方，但在下降和释放前步数耗尽，放置未完成。
- 计数: `placement_or_insertion_failure`=1 · total=1

| # | 时间(s) | 类别 | 帧范围 | 证据帧路径 | 描述 | 日志依据 |
|---|---|---|---|---|---|---|
| 1 | 32.5–34.5 | `placement_or_insertion_failure` | F29..F30 | `frames/libero_object_t0/029_t032.5.jpg`<br>`frames/libero_object_t0/030_t034.5.jpg` | 汤罐在F29和F30中仍被夹爪夹持并停留在篮筐上方，未下降到放置位置且未释放；回合因步数耗尽结束，物体未完成放入篮筐。 | cell 13: goto step_before=268, step_after=280; EpisodeOver: the step budget is used up (280 of 280); gripper open was not executed. |

### libero_goal_t0

- 视频: `eval_libero/libero_goal_t0_s0-20261216T020351/video.mp4` (sha256 `595101b0d43cdc4e…`)
- 指令: Open the middle layer of the drawer
- 运行结果: success=False · step 250/300 · turns 23
- 过程总结: 机械臂四次独立接近中层抽屉把手的尝试均在视频帧和日志中显示发生碰撞或非计划接触并被阻挡，任务最终失败。
- 计数: `collision_or_unintended_contact`=4 · total=4

| # | 时间(s) | 类别 | 帧范围 | 证据帧路径 | 描述 | 日志依据 |
|---|---|---|---|---|---|---|
| 1 | 25.3–27.3 | `collision_or_unintended_contact` | F22..F23 | `frames/libero_goal_t0/022_t025.3.jpg`<br>`frames/libero_goal_t0/023_t027.3.jpg` | 机械臂从侧面接近中层抽屉把手时与工作区物体或结构发生非计划接触并被阻挡，随后回撤。 | cell 10: Move: BLOCKED at (0.586, -0.078, 0.164); the arm pressed on something at full force and stopped, then pulled the hand 5 cm back. |
| 2 | 34.9–36.9 | `collision_or_unintended_contact` | F31..F32 | `frames/libero_goal_t0/031_t034.9.jpg`<br>`frames/libero_goal_t0/032_t036.9.jpg` | 机械臂在恢复后再次直线接近中层把手时与工作区物体或结构发生碰撞并被阻挡，随后回撤。 | cell 14: Move: BLOCKED at (0.554, -0.078, 0.165); the arm pressed on something at full force and stopped, then pulled the hand 5 cm back. |
| 3 | 42.1–44.1 | `collision_or_unintended_contact` | F38..F40 | `frames/libero_goal_t0/038_t042.1.jpg`<br>`frames/libero_goal_t0/040_t044.1.jpg` | 机械臂从较高姿态接近目标区域时与工作区中的物体或结构发生非计划接触并停止。 | cell 17: Move: BLOCKED at (0.447, -0.069, 0.187); the hand stopped behind its plan and was pressing on something. |
| 4 | 56.5–58.5 | `collision_or_unintended_contact` | F53..F55 | `frames/libero_goal_t0/053_t056.5.jpg`<br>`frames/libero_goal_t0/055_t058.5.jpg` | 机械臂在再次调整路径后接近中层把手时与工作区物体或结构发生碰撞并被阻挡，随后回撤，未完成抓取或开抽屉。 | cell 23: Move: BLOCKED at (0.571, -0.065, 0.155); the arm pressed on something at full force and stopped, then pulled the hand 5 cm back. |

