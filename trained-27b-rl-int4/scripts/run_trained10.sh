#!/usr/bin/env bash
set -uo pipefail
ROOT=/media/ubuntu/新加卷1/czx-station/Fast-RUA
W=/media/ubuntu/新加卷1/czx-station/work
D=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4
export RUA_HARNESS_ENV=$W/env.sh
export OPENAI_API_KEY="${OPENAI_API_KEY:-local-eval}"
export API_BASE=http://127.0.0.1:18080/v1
export MODEL=fast-rua-27b-rl-int4
export SEED=0
export OUT_DIR=$D/results/expanded_eval/trained_27b_rl_int4
cd "$ROOT"
for TASK in libero_spatial_t0 libero_spatial_t1 libero_spatial_t2 \
            libero_object_t0 libero_object_t1 libero_object_t2 \
            libero_goal_t0 libero_goal_t1 \
            libero_10_t0 libero_10_t1; do
  echo "=== $TASK $(date +%H:%M:%S) ==="
  TASK=$TASK bash examples/eval/eval_libero.sh 2>&1 | tail -2
done
echo ALL_DONE
