# P1b round 4 — four fixes, and a stop

Scope: harness tool layer only. No training, no weight change, no change to the success predicate,
the evaluator or the task configs. 8080 (Qwen4) and 18300 (SAM3) untouched.

## 1. Task-level completion

`place_verified` now reports `placement.task = {objects_placed, n_objects, placed_ids, complete}`.
`n_objects` comes from the instruction ("both the X and the Y" → 2). A placement is only counted once
per distinct object. The receipt prints `task: 1/2 objects placed`.

Two different numbers are now reported separately, which is what the round-3 report got wrong:

* **single-placement success**: PLACED calls / judged calls;
* **task completion**: strict simulator success (what the benchmark decides).

`libero_10_t0` is the case that exposed this: it placed the can correctly (1.1 cm) and then ran out of
steps on the bottle. One placement is not a finished task.

## 2. goal_t0's context overflow

The prompt grew to 33 k tokens with only 7 pictures and 54 k characters of text, so the growth was
multimodal tokens (≈2.3 k each), not text alone. Fixed with two settings, both of which the official
harness supports:

* `RUA_HARNESS_IMAGES_MAX=6`, `RUA_HARNESS_IMAGES_LOW=4` (was 20/14);
* a new text window: `RUA_HARNESS_TEXT_MAX_CHARS=40000`, `TEXT_LOW_CHARS=28000`,
  `KEEP_RECENT_TURNS=6` — past the budget the oldest tool outputs are folded into one-line
  placeholders, newest six turns untouched (`runtime/conversation.py: fold_text`).

Result: `libero_goal_t0` ran to 300 steps / 21 turns with **max prompt 15 626 tokens** (was 33 k), one
fold event, no overflow. It is no longer an infrastructure error and is counted normally.

## 3. Empty grasps

Measured cause, from the round-3 records: every `spatial` empty closed with the fingers *outside* the
bowl wall after the descent stopped 17–22 mm short on the rim. The bowls are 9–10 cm across; the
panda's fingers open 8 cm. A centre grasp cannot straddle the wall, and a rim grasp puts the closing
pads outside it.

Attempts and their measured outcomes:

| attempt | result |
|---|---|
| segmented descent (round 3) | worse: pads rest on the lid at the first step |
| step straight down past the rim | blocked by the object, moved 2–3 mm |
| side-step 2 cm then descend | stopped 30–42 mm short, still outside the wall |
| rim aim at half the width (no stroke cap) | 2/3 HELD in the bowl-only check, but 4/9 in the B group |

The last one is the best of the four, but it did not hold up at scale.

## 4. libero_10_t1's false negative

`bottom 0.0224` vs `floor 0.0326` = 1.0 cm below, with `bottom_source = "inferred from the outline's
lowest point (interior hidden)"`, `interior_visible = 0.026`. The floor of a tall basket is not seen:
it was inferred from the rim's near edge. Judging a "through the bottom" failure from an inferred
floor is wrong, so the below-floor test now only fires when the floor was **measured**, with 4 mm plus
10 mm hysteresis. The object in that run also measured 1.25 cm tall — not the cheese box — which the
size-plausibility check added in round 3 now rejects.

## Canaries

| task | strict | note |
|---|---|---|
| spatial_t0 | ❌ | bowl grasp EMPTY twice at the wall |
| object_t0 | ❌ | HELD → PLACED (0.6 cm, bottom −0.4 cm), task 1/1 complete |
| goal_t0 | ❌ | 300 steps, 21 turns, **no overflow** (fixed) |

## B group (10 tasks, seed 0) — `summary.md`

| | P1b r3 | P1b r4 |
|---|---|---|
| strict success | 1/10 | 1/10 |
| single-placement success | 2/6 | 1/4 |
| C6 vs predicate agreement | 6/6 | **2/4** |
| grasps / empty (rate) | 15/4 (26.7 %) | 9/5 (**55.6 %**) |
| wall min/med/max (s) | 21.6/31.2/146.7 | 16.1/39.1/441.0 |
| reply latency med / p95 (s) | 1.29/8.15 | 1.42/17.35 |
| tokens p/c/cached | 3,706,205/17,569/3,529,991 | 3,530,023/20,095/2,864,671 |
| infrastructure errors | 1 | **0** |

## Gate

| criterion | target | measured | verdict |
|---|---|---|---|
| empty-grasp rate | ≤20 % | 55.6 % | **fail** |
| C6 vs predicate agreement | ≥70 % | 50 % (2/4) | **fail** |
| strict success | ≥2/10 | 1/10 | **fail** |

**All three fail. Stop. Do not enter P2, do not collect teacher data.**

## What the numbers say

The context fix worked and is worth keeping (goal_t0 now runs; infra errors 0). The task-level counter
works and exposed a real reporting error.

The grasp problem is not a macro problem. The objects that fail are 9–10 cm wide bowls against an 8 cm
gripper opening. No descent strategy fixes a gripper that cannot span the object: a rim grasp puts both
pads outside the wall, a centre grasp puts both inside. The honest next step is either (a) a grasp that
approaches the rim from the side with the hand rotated (a horizontal pinch on the wall), which is a new
capability and not a fix, or (b) accept that these bowls are out of reach for this gripper and stop
counting them as harness failures.

The agreement rate fell because there are fewer judged placements (4), and one of them (`object_t2`)
succeeded while the checker said UNVERIFIED. That is the same thin-sample problem as round 3, now in
the other direction.
