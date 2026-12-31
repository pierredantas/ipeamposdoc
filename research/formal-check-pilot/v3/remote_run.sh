#!/bin/bash
# Usage: remote_run.sh trial|run. llama.cpp serves one model at a time on port 8080.
set -euo pipefail
cd ~/pilot
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export LMSTUDIO_URL=http://localhost:8080/v1/chat/completions
IMAGE=ghcr.io/ggml-org/llama.cpp:server-cuda
for pair in google/gemma-4-12b-qat:gemma-4-12B-it-QAT-Q4_0.gguf \
            google/gemma-4-26b-a4b-qat:gemma-4-26B-A4B-it-QAT-Q4_0.gguf \
            qwen2.5-14b-instruct-mlx:Qwen2.5-14B-Instruct-Q4_K_M.gguf; do
  model=${pair%%:*}; file=${pair##*:}
  docker rm -f llm >/dev/null 2>&1 || true
  docker run -d --name llm --gpus all -p 127.0.0.1:8080:8080 -v ~/models:/models $IMAGE \
    -m /models/$file -c 8192 --parallel 1 -ngl 999 --jinja --reasoning off --host 0.0.0.0 --port 8080 >/dev/null
  for i in $(seq 1 120); do curl -sf localhost:8080/health >/dev/null && break; sleep 5; done
  curl -sf localhost:8080/health >/dev/null
  if [ "$1" = trial ]; then
    python3 trial.py $model dev
  else
    name=$(echo $model | tr '/.' '__')
    for mode in direct working; do
      python3 v2/run_judge.py $model $mode data_v3 data_v3/natural data_v3/judge/${name}_$mode.csv
      echo "DONE $model $mode $(date -u)"
    done
  fi
  docker logs llm 2>&1 | grep -ci error || true
  docker rm -f llm >/dev/null
done
echo "$1 DONE $(date -u)"
