# P1b round 3 — the three fixes, and the gate

Scope: harness tool layer only. No training, no weight change, no change to the success predicate,
the evaluator or the task configs. No behaviour review, no upload.

## 1. Vertical acceptance, by target type

`place_aim.placement_error` / `verdict` no longer use a fixed vertical tolerance. Acceptance now asks
the same geometric question the predicate does:

* **in a container**: inside the opening (by the object's own half-width), bottom not below the inner
  bottom by more than 4 mm, and not hovering: bottom within half the wall height (or 3 cm for shallow
  containers) of the inner bottom. A drop from height that settles in the basket counts;
* **on a surface**: over the surface's extent, bottom within 12 mm of the top plane.

Checked offline against the four failure modes seen in P1b:

| case | old | new |
|---|---|---|
| object_t2: dropped in from +15 cm, settled | DROPPED_OUTSIDE (5 cm cap) | **PLACED** |
| bottom 9 cm over the inner bottom (still falling / on the rim) | PLACED | **DROPPED_OUTSIDE** |
| bottom 5 mm under the inner bottom (on the table beside) | PLACED | **DROPPED_OUTSIDE** |
| on a plate, resting | PLACED | PLACED |

## 2. Empty grasps

Segmented descent was implemented and **made things worse** (the pads rest on the lid at the first
intermediate height), so it was replaced by what the data supported: one descent whose aim height is
corrected by the measured rim profile (90th percentile of the outline's depth), with the profile
measured **once**, before the hand moves. Re-measuring it after the hand moved gave a 12 cm "spread"
and sent the hand to the wrong height.

A re-measurement plausibility check was also added: after a release, the object is only accepted if
its size matches the object that was grasped (±20 %, ≥2 cm) and it is within 20 cm of the release
point. Before that, `object_t2` was "verified" against a 13 cm patch of basket wall.

| round | grasps | empty | rate |
|---|---|---|---|
| P1 | 12 | 2 | 16.7 % |
| P1b r2 | 13 | 6 | 46.2 % |
| **P1b r3** | 15 | 4 | **26.7 %** |

Gate is ≤20 %: **not met** (26.7 %), though it is down from 46.2 %.

## 3. goal_t0

`place_aim.is_placement_task` classifies instructions. "Open the middle layer of the drawer" is an
articulation task: `place_verified` now answers `NOT_A_PLACEMENT` and is excluded from placement
metrics. A drawer affordance (handle localisation + pull direction) was **not** built — that is a new
capability, not a fix, and the instruction says not to add new macros.

## Canaries (seed 0, one run each)

| task | strict | result |
|---|---|---|
| libero_spatial_t0 | ❌ | grasp EMPTY twice ("no 'metal bowl at 0.464 0.188' outlined"), place UNVERIFIED (11 steps left) |
| libero_object_t0 | ❌ | HELD → place DROPPED_OUTSIDE (bottom 6.6 cm over the inner bottom: the can caught on the rim), re-grasp BLOCKED |
| libero_goal_t0 | ❌ | gateway_error (32 989 > 32 768 tokens), correctly classified non-placement |

The canaries did show the fixes working: `object_t0` in an earlier run of the same code produced
`PLACED` with bottom 0.2 cm over the inner bottom and 1.6 cm lateral, judged consistent with the
predicate.

## B group (10 tasks, seed 0) — `summary.md`

| | P1b r2 | P1b r3 |
|---|---|---|
| strict success | 2/10 | **1/10** |
| strict success, goal_t0 excluded | 2/9 | 1/9 |
| placement calls judged | 5 | 6 |
| C6 = PLACED | 1 | 1 |
| **C6 vs predicate agreement** | 3/5 (60 %) | **6/6 (100 %)** |
| C6→C7 (placement tasks) | 40 % | 100 % (1 of 1 PLACED) |
| grasps / empty | 13 / 6 (46.2 %) | 15 / 4 (26.7 %) |
| lateral median / max | 1.9 / 5.7 cm | 4.5 / 8.6 cm |
| vertical median / max | +4.9 / +15.3 cm | +5.8 / +12.0 cm |
| wall min/med/max (s) | 14.4/34.2/130.6 | 21.6/31.2/146.7 |
| reply latency med / p95 (s) | 1.47/7.9 | 1.29/8.15 |
| tokens p/c/cached | — | 3,706,205 / 17,569 / 3,529,991 |
| infrastructure errors | 1 (goal_t0) | 1 (goal_t0, 33 374 tokens) |

The 100 % agreement is real but thin: only one run in the whole B group produced a `PLACED`, and it
was the one that succeeded. The other five judged runs all ended `DROPPED_OUTSIDE` or `UNVERIFIED`
and all failed, so the two rules now agree — but on very few positive cases.

## Gate

| criterion | target | measured | verdict |
|---|---|---|---|
| empty-grasp rate | ≤20 % | 26.7 % | **fail** |
| C6 vs predicate agreement | ≥70 % | 100 % (6/6) | pass |
| strict success | ≥2/10 | 1/10 | **fail** |

**Two of three fail: stop. Do not enter P2.**

## Why it is worse, not better

The agreement fix is correct and the empty-grasp rate halved, but success fell from 2/10 to 1/10.
Two causes are visible in the records:

1. `libero_10_t0` ("put both the alphabet soup and the tomato sauce in the basket") put the can in
   correctly (1.1 cm lateral, bottom 0.2 cm over the inner bottom) and then ran out of steps trying to
   grasp the bottle, which had fallen over. `place_verified` can only judge *one* placement; a task
   that asks for two objects is not "done" when the first one is placed. My C6 is a per-call check,
   not a task-completion check, and I have been reporting it as if it were.
2. `object_t2` succeeded while my check said PLACED at 8.6 cm lateral — the can bounced into the
   basket. Lateral tolerance is not what decides that task, and my number happened to agree.

So the honest reading is: the acceptance rule now matches the predicate on the cases observed, but
the pipeline still fails mostly at the *second* object and at grasps that close on a rim. Those are
the two things to fix before any P2 work, and neither is a placement-aiming problem.
