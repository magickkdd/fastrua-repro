# P1c PoC — two wall grasps, and a hard stop

Scope: harness tool layer only. No training, no weight change, no change to the success predicate,
the evaluator or the task configs. 8080 (Qwen4) and 18300 (SAM3) untouched.

## Pre-flight check 1: wall thickness

Measured from the real depth pictures of the LIBERO scene (back-projected outline, rim band fitted to a
circle, per-azimuth radial width over 16 slices), not assumed:

| bowl | outer diameter | fitted rim radius | wall thickness (median) | IQR | slices |
|---|---|---|---|---|---|
| black bowl (spatial_t0, T1) | 95.2 mm | 53.8 mm | **2.19 mm** | 1.78–2.32 | 16 |
| bowl (spatial_t0, T2) | 96.1 mm | 53.9 mm | **2.20 mm** | 1.91–2.70 | 16 |
| black bowl (repeat) | 95.1 mm | 53.8 mm | **2.18 mm** | 1.78–2.32 | 16 |

**Confidence: medium-high.** The three independent captures agree within 0.02 mm, the rim circle fits
with residuals under 1 mm, and the fitted radius matches the measured outline (53.8 mm vs 47.6 mm
half-width of the *visible* outline — the gap is the hidden far side). The wall is not resolved to
sub-millimetre precision by a 512² depth image, but 2.2 mm vs the 12 mm "thin wall" threshold is not
close.

**Judgement on the given criterion.** `D − 2t = 95.2 − 4.4 = 90.8 mm`, which is **> 80 mm**, so
inside-expand is *not* feasible for these bowls on this gripper. Per the instruction this is written as
"not feasible for this bowl on this gripper", not "physically impossible".

## Pre-flight check 2: the 27B-RL reference

`Fast-RUA-27B-RL` 4-bit, same ten task names, same seed 0, same harness settings: **10/10 strict
success** (spatial 136/160/149 steps, object 153/146/145, goal 179/118, libero_10 337/487; 5–18 turns).
Recorded in `results/trained-27b-rl-int4/` in the repro repo. This is the evidence that the ten tasks
are completable in this very environment — the base model's failures are not "the task cannot be done".

## What was implemented

* `grasp_verified(..., mode="top" | "side_pinch" | "inside_expand")`.
* `side_pinch`: level approach to the near wall, closing across it, lift keeping the attitude, then a
  **visual** lift check (object centre must move with the hand within 4 cm of relative-pose drift).
* `inside_expand`: fingers down inside the rim, open outward, lift, same visual check.
* `measure_verified` now returns `.rim` / `.rim_ok`: rim point, tangent, in/out normals, visible arc
  coverage, depth quality, wall thickness and whether it is trusted; `REOBSERVE_REQUIRED` when not.
* `place_verified` uses the grasp offset **measured in the hand after the grasp**, tagged with the mode
  that produced it — no top-grasp assumption is carried over.
* No object truth, contact pairs or `holding` truth is used anywhere in the two new modes; `HELD`
  requires the visual lift check, and a lift that cannot be verified returns `UNVERIFIED`.

## Canary results

| mode | task | C4 | strict | what happened |
|---|---|---|---|---|
| side_pinch | libero_spatial_t0 | ✗ | ✗ | rim estimated fine (r 52.3 mm, wall 2.7 mm, arc 75 %); the level tip lost 50 mm of position, so the pads were not on the wall |
| inside_expand | libero_spatial_t0 | ✗ | ✗ | refused before moving: inner diameter 99 mm vs 80 mm stroke |

## Why both stop

* **inside_expand** is arithmetically out: 99 mm inside, 80 mm of stroke. It now refuses with `IK_FAIL`
  and says why, instead of closing inside the bowl and reporting an empty grasp.
* **side_pinch** is a wrist problem, not a planning problem. Every pose on the path is reachable
  (`goto_guarded(dry_run=True)` says OK at z 0.10/0.08/0.06/0.05 for pitch 0/30/60/90). The failure is
  the *rotation into level*: tipping the wrist from pitch 90 to 0 at the wall moves the grasp point
  50 mm. A 2.7 mm wall needs about 3 mm of placement accuracy, so the level hand cannot be put on it.

## Hard-stop check

The instruction's stop condition is "within two rounds, C4 visual verification < 1/3, or the main
failure is IK / arm-table collision". Measured:

* C4 (visually verified holds) in this PoC: **0/2** — below 1/3;
* the dominant failure in both modes is `IK_FAIL` (level-tip position loss; inside reach short by 19 mm).

**Both halves of the stop condition are met: stop here.** No B-group run of the new modes, no P2.

## What this does not say

It does not say the bowls are un-graspable in general. A different end effector (wider stroke, or a
finger that can hook a 2.2 mm wall) or a wrist that holds position through a 90° tip would change both
numbers. What is now measured is that **this gripper, at this wrist, on this table** cannot do it, and
that the two numbers that decide it (99 mm inside, 50 mm tip drift) are recorded rather than guessed.

## Files

* `benches/place_aim.py`: `rim_candidate`, wall/arc quality gates.
* `benches/verified.py`: `_grasp_side_pinch`, `_grasp_inside_expand`, `_verify_lift`, mode dispatch,
  measured grasp offset.
* `benches/results.py`: `Receipt.rim`, `Receipt.rim_ok`.
* `benches/libero/proxy.py`: `mode=` on `grasp_verified`.
