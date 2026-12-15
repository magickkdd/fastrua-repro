#!/usr/bin/env bash
# Reproduce the 3 LIBERO tasks (Mode B: reuse already-running Qwen service).
set -euo pipefail
ROOT=${ROOT:-/media/ubuntu/新加卷1/czx-station/Fast-RUA}
WORK=${WORK:-/media/ubuntu/新加卷1/czx-station/work}
export RUA_HARNESS_ENV="$WORK/env.sh"
: "${OPENAI_API_KEY:?set OPENAI_API_KEY in env (never write it here)}"
export API_BASE=http://127.0.0.1:8080/v1
export MODEL=Qwen4-35B-A3B
export SEED=0
export OUT_DIR="$WORK/eval_libero"
cd "$ROOT"
for TASK in libero_spatial_t0 libero_object_t0 libero_goal_t0; do
  TASK=$TASK bash examples/eval/eval_libero.sh
done
