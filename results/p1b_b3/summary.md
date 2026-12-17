# P1b (placement aiming) vs P1 (verified skills)

| | P1 | P1b |
|---|---|---|
| strict success | 1/10 | **2/10** |
| C4 held | 7 | 6 |
| C6 placement verified | 6 | 1 |
| C7 strict success | 1 | 2 |
| **C6→C7** | 0.167 | **2.0** |
| lateral error median / p95 / max (cm) | — | 1.86 / 5.72 / 5.72 |
| vertical error median / max (cm) | — | 4.92 / 15.26 |
| orientation error median (deg) | — | 38.3 |
| grasps / empty (rate) | 12/2 (0.167) | 13/6 (0.462) |
| directed corrections applied | — | 2 |
| wall min/med/max (s) | 21.8/61.1/113.1 | 15.5/25.6/146.4 |
| reply latency med/p95 (s) | 1.52/8.34 | 1.26/13.33 |
| tokens p/c/cached | 5609390/30044/5376242 | 3740059/18496/3594150 |
| infrastructure errors (excluded from success) | 0 | 1 |

| task | P1 success | P1b success | steps | turns | end | C6 | place verdicts | lateral cm | vertical cm |
|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | ❌ | 220/220 | 13 | episode_over | ❌ |  | - | - |
| libero_spatial_t1 | ❌ | ✅ | 209/220 | 7 | episode_over | ❌ | UNVERIFIED | - | - |
| libero_spatial_t2 | ❌ | ❌ | 220/220 | 11 | episode_over | ❌ | UNVERIFIED | - | - |
| libero_object_t0 | ❌ | ❌ | 280/280 | 12 | episode_over | ❌ |  | - | - |
| libero_object_t1 | ✅ | ❌ | 245/280 | 60 | finish | ❌ | DROPPED_OUTSIDE | 5.7 | -11.4 |
| libero_object_t2 | ❌ | ✅ | 138/280 | 10 | episode_over | ❌ | DROPPED_OUTSIDE | 1.3 | +15.3 |
| libero_goal_t0 | ❌ | ❌ | 134/300 | 32 | gateway_error | ❌ |  | - | - |
| libero_goal_t1 | ❌ | ❌ | 300/300 | 20 | episode_over | ❌ |  | - | - |
| libero_10_t0 | ❌ | ❌ | 519/520 | 18 | finish | ✅ | PLACED,UNVERIFIED | 1.9 | +4.9 |
| libero_10_t1 | ❌ | ❌ | 520/520 | 47 | episode_over | ❌ |  | - | - |
