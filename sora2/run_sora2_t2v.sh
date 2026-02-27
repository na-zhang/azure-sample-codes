#!/usr/bin/env bash

set -euo pipefail

run_count=${1:-3}

if ! [[ "$run_count" =~ ^[0-9]+$ ]] || [ "$run_count" -le 0 ]; then
  echo "Run count must be a positive integer (got: $run_count)" >&2
  exit 1
fi

for run in $(seq 1 "$run_count"); do
  echo "Run ${run}/${run_count}: python sora2_t2v.py --duration 8"
  python sora2_t2v.py --duration 8
done
