# Expanded eval: base Qwen4 vs Fast-RUA-27B-RL 4-bit (10 LIBERO tasks, seed 0)

| model | success | 95% CI | wall s min/median/max | per-turn latency median (task median) | p95 of task p95 | cached tokens |
|---|---|---|---|---|---|---|
| Qwen4-35B-A3B (base, llama-server) | 0/10 (0.0) | [0.0, 0.2775] | 29.4/56.6/501.2 | 1.475 | 7.13 | 5032714 |
| Fast-RUA-27B-RL W4A16 GPTQ (vLLM) | 10/10 (1.0) | [0.7225, 1.0] | 184.1/218.5/626.8 | 30.18 | 52.69 | 0 |

| task | base success | base steps | base turns | base end | 27B success | 27B steps | 27B turns | 27B end |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | False | 208/220 | 27 | finish | True | 136/220 | 5 | episode_over |
| libero_spatial_t1 | False | 220/220 | 38 | episode_over | True | 160/220 | 6 | episode_over |
| libero_spatial_t2 | False | 220/220 | 26 | episode_over | True | 149/220 | 7 | episode_over |
| libero_object_t0 | False | 280/280 | 13 | episode_over | True | 153/280 | 7 | episode_over |
| libero_object_t1 | False | 280/280 | 55 | episode_over | True | 146/280 | 7 | episode_over |
| libero_object_t2 | False | 263/280 | 23 | finish | True | 145/280 | 8 | episode_over |
| libero_goal_t0 | False | 250/300 | 23 | finish | True | 179/300 | 8 | episode_over |
| libero_goal_t1 | False | 300/300 | 36 | episode_over | True | 118/300 | 6 | episode_over |
| libero_10_t0 | False | 26/520 | 51 | gateway_error | True | 337/520 | 12 | episode_over |
| libero_10_t1 | False | 520/520 | 33 | episode_over | True | 487/520 | 18 | episode_over |
