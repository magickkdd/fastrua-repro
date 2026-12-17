# P1 (B) vs A — 10 LIBERO tasks, seed 0

| | A: base Qwen4 + original harness | B: base Qwen4 + verified skills |
|---|---|---|
| strict success | 0/10 | **1/10** |
| C1 grounded | 0 | 8 |
| C2 measured | 0 | 6 |
| C3 pregrasp | 0 | 9 |
| C4 held | 0 | 7 |
| C5 transported | 0 | 6 |
| C6 placement verified | 0 | 6 |
| grasps / empty | 0 / 0 | 12 / 2 |
| empty-grasp rate | None | 0.167 |
| blocked receipts | 0 | 3 |
| NO_PROGRESS blocks | 0 | 0 |
| wall s min/med/max | 29.4/56.6/501.2 | 21.8/61.1/113.1 |
| reply latency med / p95 | 1.48 / 7.13 | 1.52 / 8.34 |
| tokens p/c/cached | 5287139/30560/5032714 | 5609390/30044/5376242 |

| task | A success | A steps | A turns | B success | B steps | B turns | B end | B phases |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 208/220 | 27 | ❌ | 187/220 | 16 | finish | C3,C4,C5,C6 |
| libero_spatial_t1 | ❌ | 220/220 | 38 | ❌ | 220/220 | 16 | episode_over | C1,C3,C4,C5,C6 |
| libero_spatial_t2 | ❌ | 220/220 | 26 | ❌ | 220/220 | 47 | episode_over | C1,C3 |
| libero_object_t0 | ❌ | 280/280 | 13 | ❌ | 280/280 | 44 | episode_over | C1,C2,C3,C4,C5,C6 |
| libero_object_t1 | ❌ | 280/280 | 55 | ✅ | 143/280 | 12 | episode_over | C1,C2,C3,C4,C5,C6 |
| libero_object_t2 | ❌ | 263/280 | 23 | ❌ | 240/280 | 14 | finish | C1,C2,C3,C4,C5,C6 |
| libero_goal_t0 | ❌ | 250/300 | 23 | ❌ | 298/300 | 38 | finish | - |
| libero_goal_t1 | ❌ | 300/300 | 36 | ❌ | 300/300 | 23 | episode_over | C1,C2,C3 |
| libero_10_t0 | ❌ | 26/520 | 51 | ❌ | 339/520 | 60 | turn_limit | C1,C2,C3,C4 |
| libero_10_t1 | ❌ | 520/520 | 33 | ❌ | 520/520 | 50 | episode_over | C1,C2,C3,C4,C5,C6 |
