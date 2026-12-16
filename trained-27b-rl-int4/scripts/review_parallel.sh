#!/usr/bin/env bash
# usage: review_parallel.sh <records_root> <out_root> <concurrency> <task...>
set -uo pipefail
D=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4
ROOT=$1; OUT=$2; P=$3; shift 3
cd "$D/scripts"
n=0
for t in "$@"; do
  python3 review_videos.py "$ROOT" "$OUT" "$t" > "$OUT/raw/$t.log" 2>&1 &
  n=$((n+1))
  if (( n % P == 0 )); then wait; fi
done
wait
echo REVIEW_ALL_DONE
