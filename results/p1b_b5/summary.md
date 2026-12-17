# P1b round 3 — the three fixes

| | P1b round 2 | P1b round 3 |
|---|---|---|
| strict success (10) | 2/10 | **1/10** |
| strict success (9, goal_t0 excluded) | 2/9 | 1/9 |
| placement calls judged | 5 | 6 |
| C6 = PLACED | 0 | 1 |
| **C6 vs predicate agreement** | 0.6 | **1.0** |
| C6→C7 (placement tasks) | None | 1.0 |
| grasps / empty (rate) | 13/6 (0.462) | 15/4 (0.267) |
| lateral median / max (cm) | 3.5 / 5.72 | 4.51 / 8.56 |
| vertical median / max (cm) | 1.92 / 15.26 | 5.81 / 12.04 |
| wall min/med/max (s) | 15.5/25.6/146.4 | 21.6/31.2/146.7 |
| reply latency med/p95 (s) | 1.26/13.33 | 1.29/8.15 |
| tokens p/c/cached | 3740059/18496/3594150 | 3706205/17569/3529991 |
| infrastructure errors | 1 | 1 ['libero_goal_t0'] |

| task | strict | steps | turns | end | C6 | lateral cm | vertical cm |
|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 220/220 | 10 | episode_over | - | - | - |
| libero_spatial_t1 | ❌ | 220/220 | 12 | episode_over | UNVERIFIED | - | - |
| libero_spatial_t2 | ❌ | 209/220 | 15 | finish | - | - | - |
| libero_object_t0 | ❌ | 280/280 | 22 | episode_over | UNVERIFIED | - | - |
| libero_object_t1 | ❌ | 280/280 | 14 | episode_over | UNVERIFIED | - | - |
| libero_object_t2 | ✅ | 153/280 | 9 | episode_over | PLACED | 8.6 | +12.0 |
| libero_goal_t0 (non-placement) | ❌ | 138/300 | 28 | gateway_error | - | - | - |
| libero_goal_t1 | ❌ | 300/300 | 13 | episode_over | - | - | - |
| libero_10_t0 | ❌ | 508/520 | 41 | finish | UNVERIFIED | - | - |
| libero_10_t1 | ❌ | 318/520 | 60 | turn_limit | DROPPED_OUTSIDE | 0.5 | -0.4 |
