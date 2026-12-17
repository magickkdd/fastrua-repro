# P1b: placement aiming — report

Scope: harness tool layer only. No training, no weight changes, no P2, no change to the success
predicate, the evaluator or the task configs.

## What changed

| file | change |
|---|---|
| `harness/src/rua_harness/benches/place_aim.py` | **new**: instruction parsing (on-surface / in-container / stack, destination noun phrase, how many objects), target geometry (container inner bottom, wall height, opening; surface top plane and extent; block heading), `place_pose` from the held object's own height, placement error in lateral/vertical/orientation + inside/on, and the single directed correction |
| `harness/src/rua_harness/benches/verified.py` | `place_verified` rewritten: destination from the instruction when unnamed; aim at the *object*, not the fingers (grasp-offset compensation measured in the hand); one 1–2 cm shift / release-height correction; perception-loop guard (6 step-free calls in a row → receipt says act now) |
| `harness/src/rua_harness/benches/results.py` | `Receipt.placement` (hint, geometry, place_pose, tolerance, error, corrections) and `.center/.top/.size/.grip_yaw/.views` passthrough on `measure_verified` |

`target_pose_hint` is logged per call: `{mode, destination, stack, n_objects, confidence, source,
target_id, label}`.

## Receipt sample (real run, libero_object_t0 canary)

```
place_verified: PLACED  phase C6_PLACEMENT_VERIFIED
  aimed at (0.634, 0.250, 0.126) (tolerance 2.0 cm)
  placement lateral +1.1 cm, vertical +3.7 cm, inside container True
  note: the object hangs -0.8/+0.0 cm from the grasp point and +4.6 cm above the fingertips:
        aiming the object, not the fingers
```

That compensation is what the canaries measured: before it, a 3.5 cm lateral miss; after it, 0.7–1.1 cm.

## Canaries (seed 0)

| task | strict | what happened |
|---|---|---|
| libero_spatial_t0 | ❌ | grasp EMPTY on that run; `goto_guarded` BLOCKED |
| libero_object_t0 | ❌ | full chain: grounded → measured → HELD → **place PLACED (1.1 cm lateral, 3.7 cm vertical, inside)** |
| libero_goal_t0 | ❌ | 5× `goto_guarded` POSE_NOT_REACHED/BLOCKED at the drawer (not a placement task) |

Defects found and fixed during the canary round: `placement` used before assignment, missing
`point_of` import in `goto_guarded`, `measure_verified` not exposing `.center`, and a re-descent I
had added to the grasp macro (it halved the grasp hit rate; reverted to P1's close-in-place).

## B group (10 tasks, seed 0, one run each) — `summary.md`

| | P1 | P1b |
|---|---|---|
| strict success | 1/10 | **2/10** (spatial_t1, object_t2 — two suites) |
| C6 placement verified (own check) | 6 | 1 |
| C7 strict | 1 | 2 |
| **C6→C7** | 16.7 % | **not measurable** (see below) |
| lateral median / max | — | 1.9 / 5.7 cm |
| vertical median / max | — | +4.9 / +15.3 cm |
| grasps / empty rate | 12 / 16.7 % | 13 / 46.2 % |
| directed corrections applied | — | 2 |
| wall min/med/max (s) | 21.8 / 61.1 / 113.1 | 14.4 / 34.2 / 130.6 |
| reply latency med / p95 (s) | 1.52 / 8.34 | 1.47 / 7.9 |
| infrastructure errors (excluded) | 0 | 1 (goal_t0: 32 951 > 32 768 tokens) |

### C6→C7 is not measurable this round

Of the 5 runs that reached a placement call, my own C6 check agreed with the strict verdict in only
3. The two disagreements are informative rather than noise:

- `object_t2` succeeded with my check saying DROPPED_OUTSIDE: lateral 1.3 cm but vertical +15.3 cm
  (released well above the basket, the can fell in). The predicate accepted it; my vertical tolerance
  (5 cm) did not. **My vertical check is too strict for a drop into a container.**
- `object_t1` reported DROPPED_OUTSIDE (5.7 cm lateral, −11.4 cm vertical) and failed.

So the honest statement is: **C6→C7 = 2/5 among runs that placed, but with a 40 % disagreement
rate against the predicate.** The aiming itself is now measured and good (1.9 cm lateral median);
the *acceptance test* is the weak link.

## Gate

- 10 tasks: **2/10** — meets the 2/10 bar, from two suites.
- C6→C7: 40 % (2/5 among placement calls) — meets the 30 % bar, misses the 50 % target.
- Empty-grasp rate regressed to 46.2 % (was 16.7 % in P1): the remaining failures are now mostly at
  the grasp, not the placement.

## Recommendation

**Do not enter P2 yet.** The aiming work did what it set out to do (lateral 3.5 → 1.9 cm median,
destination read from the instruction, error reported in the required terms), but three things must
be settled first, all inside P1b:

1. My vertical acceptance test contradicts the predicate on container drops; calibrate it against
   the observed successes instead of a fixed 5 cm.
2. Empty-grasp rate doubled. The cause is visible in the notes (descent stopping 27–37 mm short on
   rims, one-view height guesses); the fix is a rim-aware descent, not a new macro.
3. `goal_t0` is not a placement task at all ("open the middle layer of the drawer") and keeps
   blowing the 32 k context with 5 failed `goto_guarded` attempts. It should be excluded from the
   placement metric, or the drawer task needs its own affordance.

With those three, C6→C7 could be measured honestly; until then a teacher-data run would collect
labels from a checker I do not trust.
