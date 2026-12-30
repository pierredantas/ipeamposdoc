#!/bin/zsh
# Judge run of plan_v3a_scale.md. Usage: run_v3.sh DATA_DIR. Resumes if rerun.
set -eu
cd "${0:A:h}/.."
data=$1
lms=/Users/user/.lmstudio/bin/lms
mkdir -p $data/judge
$lms server start
for model in google/gemma-4-12b-qat google/gemma-4-26b-a4b-qat qwen2.5-14b-instruct-mlx; do
  $lms unload $model >/dev/null 2>&1 || true
  $lms load $model --context-length 8192 --identifier $model -y >/dev/null
  for mode in direct working; do
    out=$data/judge/${${model//\//_}//./_}_$mode.csv
    python3 v2/run_judge.py $model $mode $data $data/natural $out
    echo "DONE $model $mode $(date)"
  done
  $lms unload $model
done
echo "RUN DONE $(date)"
