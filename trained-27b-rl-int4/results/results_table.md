# Expanded eval — per-task metrics (10 LIBERO tasks, seed 0)

## 基础 Qwen4-35B-A3B (llama-server)

| task | success | score | steps/limit | turns | episode wall s | reply latency median s | reply latency P95 s | tool/sim s | prompt tok | completion tok | cached tok | end | tool calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 0 | 208/220 | 27 | 44.5 | 1.35 | 2.08 | 2.5 | 359755 | 2408 | 352056 | finish | camera:9, depth:3, find:6, goto:9, gripper:6, home:1, image:3, look:6, measure:10, state:8, things:5, to_world:5 |
| libero_spatial_t1 | ❌ | 0 | 220/220 | 38 | 69.9 | 1.445 | 2.03 | 3.31 | 586621 | 2921 | 567795 | episode_over | find:29, goto:14, home:1, image:2, look:16, measure:22 |
| libero_spatial_t2 | ❌ | 0 | 220/220 | 26 | 37.4 | 0.91 | 1.86 | 2.56 | 287409 | 1409 | 275024 | episode_over | find:9, goto:7, gripper:5, look:4, measure:7, state:4, to_world:7 |
| libero_object_t0 | ❌ | 0 | 280/280 | 13 | 29.4 | 1.34 | 7.03 | 2.45 | 139873 | 1029 | 128301 | episode_over | camera:1, find:15, goto:5, gripper:1, look:3, measure:6, state:1, task:1 |
| libero_object_t1 | ❌ | 0 | 280/280 | 55 | 140.5 | 1.49 | 7.02 | 2.44 | 1124287 | 5183 | 1050255 | episode_over | camera:1, depth:20, find:12, goto:5, gripper:2, home:2, image:4, look:29, measure:7, state:8, task:1, to_world:6 |
| libero_object_t2 | ❌ | 0 | 263/280 | 23 | 46.2 | 1.72 | 2.22 | 2.15 | 293752 | 2215 | 286489 | finish | find:8, goto:6, gripper:2, look:13, measure:4, state:2, things:2, to_world:12 |
| libero_goal_t0 | ❌ | 0 | 250/300 | 23 | 41.4 | 1.5 | 2.55 | 1.88 | 320542 | 2206 | 311414 | finish | find:4, goto:33, look:7, measure:6, state:5, task:1, to_pixel:3 |
| libero_goal_t1 | ❌ | 0 | 300/300 | 36 | 67.0 | 1.46 | 3.49 | 3.72 | 548893 | 3442 | 530044 | episode_over | depth:4, find:25, goto:6, gripper:2, home:1, image:2, look:12, measure:13, state:2, task:1, to_world:13 |
| libero_10_t0 | ❌ | 0 | 26/520 | 51 | 501.2 | 1.76 | 7.13 | 1.15 | 1099225 | 5951 | 1024796 | gateway_error | depth:1, find:3, goto:1, image:23, look:29, measure:8, task:1 |
| libero_10_t1 | ❌ | 0 | 520/520 | 33 | 72.0 | 1.56 | 3.28 | 4.73 | 526782 | 3796 | 506540 | episode_over | camera:4, depth:3, find:6, goto:15, gripper:9, image:2, look:13, measure:13, state:8, task:1, to_pixel:23, to_world:6 |

## Fast-RUA-27B-RL 4-bit (vLLM)

| task | success | score | steps/limit | turns | episode wall s | reply latency median s | reply latency P95 s | tool/sim s | prompt tok | completion tok | cached tok | end | tool calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ✅ | 1 | 136/220 | 5 | 184.1 | 37.04 | 41.0 | 1.88 | 49561 | 540 | 0 | episode_over | find:3, goto:5, gripper:1, look:4, measure:6, state:2, task:1 |
| libero_spatial_t1 | ✅ | 1 | 160/220 | 6 | 187.0 | 27.19 | 43.27 | 1.76 | 64806 | 574 | 0 | episode_over | find:1, goto:5, gripper:1, look:5, measure:6, state:1, task:1 |
| libero_spatial_t2 | ✅ | 1 | 149/220 | 7 | 224.2 | 29.3 | 52.69 | 1.63 | 75647 | 690 | 0 | episode_over | find:2, goto:6, gripper:1, look:6, measure:5, state:3, task:1, to_world:1 |
| libero_object_t0 | ✅ | 1 | 153/280 | 7 | 222.6 | 32.96 | 38.37 | 1.44 | 76082 | 684 | 0 | episode_over | find:2, goto:5, gripper:1, look:8, measure:5, state:1, task:1, to_world:5 |
| libero_object_t1 | ✅ | 1 | 146/280 | 7 | 214.4 | 29.36 | 39.98 | 1.41 | 76104 | 661 | 0 | episode_over | find:1, goto:5, gripper:1, look:6, measure:6, state:1, task:1, to_world:4 |
| libero_object_t2 | ✅ | 1 | 145/280 | 8 | 265.0 | 31.19 | 47.52 | 1.47 | 90845 | 831 | 0 | episode_over | find:4, goto:5, gripper:1, look:7, measure:7, state:1, task:1, to_pixel:1, to_world:8 |
| libero_goal_t0 | ✅ | 1 | 179/300 | 8 | 198.0 | 20.71 | 49.55 | 1.41 | 85623 | 612 | 0 | episode_over | find:2, goto:7, gripper:1, look:6, measure:2, state:1, task:1, to_world:4 |
| libero_goal_t1 | ✅ | 1 | 118/300 | 6 | 194.5 | 29.82 | 42.59 | 1.36 | 64380 | 605 | 0 | episode_over | goto:5, gripper:1, look:5, measure:5, state:2, task:1, to_world:1 |
| libero_10_t0 | ✅ | 1 | 337/520 | 12 | 367.9 | 30.54 | 39.3 | 2.88 | 155933 | 1139 | 0 | episode_over | find:4, goto:12, gripper:4, look:11, measure:6, task:1, to_world:5 |
| libero_10_t1 | ✅ | 1 | 487/520 | 18 | 626.8 | 35.85 | 44.23 | 4.34 | 272382 | 1924 | 0 | episode_over | camera:1, find:1, goto:16, gripper:5, look:19, measure:12, state:3, task:1, to_world:14 |

