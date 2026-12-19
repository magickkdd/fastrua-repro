# Expanded evaluation: original harness vs final P1D version

15 tasks (spatial/object/goal x t0-t4) x seeds 0/1/2 = 45 episodes per arm; libero_10 excluded per the user decision.

| Metric | baseline (P1D off) | final (P1D on, v64) |
|---|---|---|
| Strict success | 12/45 | 22/45 |
| Valid episodes | 45/45 | 45/45 |
| Wall time | 60.3 min | 67.6 min |
| Simulator steps | 11107 | 9606 |
| libero_spatial | 2/15 | 7/15 |
| libero_object | 7/15 | 9/15 |
| libero_goal | 3/15 | 6/15 |

Per-task success (3 seeds each):

| Task | baseline | final |
|---|---|---|
| libero_goal_t0 | 0/3 | 0/3 |
| libero_goal_t1 | 2/3 | 3/3 |
| libero_goal_t2 | 1/3 | 2/3 |
| libero_goal_t3 | 0/3 | 0/3 |
| libero_goal_t4 | 0/3 | 1/3 |
| libero_object_t0 | 2/3 | 1/3 |
| libero_object_t1 | 0/3 | 2/3 |
| libero_object_t2 | 2/3 | 2/3 |
| libero_object_t3 | 2/3 | 3/3 |
| libero_object_t4 | 1/3 | 1/3 |
| libero_spatial_t0 | 0/3 | 1/3 |
| libero_spatial_t1 | 1/3 | 3/3 |
| libero_spatial_t2 | 0/3 | 1/3 |
| libero_spatial_t3 | 1/3 | 2/3 |
| libero_spatial_t4 | 0/3 | 0/3 |
