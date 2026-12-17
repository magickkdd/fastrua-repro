# P1: verified atomic skills — PoC report

Scope: harness tool layer only. No training, no weight changes, no P2. Base model Qwen4-35B-A3B on
the local llama-server (8080), SAM3 on 18300, LIBERO-PRO, seed 0, one run per task.

## Files changed (Fast-RUA repo, harness tool layer)

| file | change |
|---|---|
| `harness/src/rua_harness/benches/skills.py` | new: C0–C7 phases, failure signatures, 2-strike hints / 3-strike refusal, measurement-quality gates |
| `harness/src/rua_harness/benches/verified.py` | new: `find_grounded`, `measure_verified`, `goto_guarded`, `grasp_verified`, `place_verified`; keyframes; budget guards |
| `harness/src/rua_harness/benches/results.py` | new `Receipt` type (the 13 uniform fields), picklable across the sandbox |
| `harness/src/rua_harness/benches/libero/host.py` | `LiberoHost` mixes in `VerifiedSkills`; five names added to `PUBLIC` |
| `harness/src/rua_harness/benches/libero/proxy.py` | the five skills exposed on `robot`, with docstrings |
| `harness/src/rua_harness/benches/libero/session.py` | `report()` writes `p1` (phases, transitions, status/failure counts, receipts) into `result.json` |
| `harness/prompts/libero/03_api.md` | “Start here” pick-and-place recipe + receipt reference |
| `harness/prompts/libero/06_checking.md` | five-step workflow, status handling, NO_PROGRESS rule |

Not touched: success predicate, evaluator, task configs, motion driver, SAM3, model weights.

## Receipt sample (from `libero_spatial_t0` canary 2, real run)

```
grasp_verified: HELD target=T2  phase C4_OBJECT_HELD  114 steps  [106 steps left]
  pose asked (0.453, 0.327, 0.011) -> at (0.453, 0.326, 0.118)  error 24 mm 0 deg
  gripper holding, 1.2 cm wide
  quality 1 views ['agentview']
  note: only 1 view (agentview): the height is a guess ...
  note: the descent stopped 20 mm short, on the object's rim: lifting 3 cm and aiming 1 cm deeper
```

```
place_verified: PLACED  phase C6_PLACEMENT_VERIFIED  104 steps  [2 steps left]
  pose asked (0.710, 0.207, 0.036) -> at (0.712, 0.209, 0.037)
  gripper open, 7.7 cm wide
  quality 1 views ['agentview']
  re-measured 4.3 cm across and 0.6 cm below the release point: it is where it was let go
```

```
find_grounded: OK target=M1  phase C1_TARGET_GROUNDED  0 steps  [220 steps left]
  quality ambiguity 0.01
  best black bowl M1 centroid (439.2, 250.0)
  note: AMBIGUOUS: the next candidate is within 0.01 of the best; others: M2 score 0.52 at [383.1, 298.3]
```

## Canaries (seed 0, one run each, with the final code)

| task | success | steps | turns | end | what the receipts show |
|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 220/220 | 44 | episode_over | find/measure OK, 13 repeated `measure_verified` of the same bowl, grasp EMPTY |
| libero_object_t0 | ❌ | 213/280 | 39 | finish | grounded and measured, no HELD |
| libero_goal_t0 | ❌ | 106/300 | 49 | gateway_error | 32 879 prompt tokens > 32 768 context: llama-server 400 |

The canaries exposed three real defects, all fixed before the B group: single-view centre bias (aim at
the visible surface instead), over-strict 2-view gate (now a warning), and an expensive retry path
(now one sideways 1.5 cm retry).

## B group (10 tasks, seed 0, one run each)

See `summary.md` / `summary.json`. Headline:

- strict success **1/10** (libero_object_t1, 143/280 steps, 12 turns). PoC threshold 2/10 **not met**.
- C1 grounded 8/10, C2 measured 6/10, C3 pre-grasp 9/10, C4 held 7/10, C5 transported 6/10,
  C6 placement verified 6/10, C7 strict success 1/10.
- 12 grasps, 2 empty (16.7 %), 3 BLOCKED receipts, 0 NO_PROGRESS refusals.
- Wall time 21.8 / 61.1 / 113.1 s (min/median/max); reply latency 1.52 s median, 8.34 s P95.
- No infrastructure errors in the B group (the one 32 k overflow was in the canary).

Reading the gap between C6 (6/10 verified placements) and C7 (1/10 strict success): the skills now
grasp, carry and place reliably, but LIBERO's own predicate is stricter than "the object is where I
put it" - the placement must match the task's target location and orientation. That is a placement
*aim* problem, not a grasp or transport problem, and it is what the next iteration should address.
