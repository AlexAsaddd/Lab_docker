#!/bin/bash
set -e

echo "=== Starting vLLM server ==="
python -m vllm.entrypoints.openai.api_server \
    --model "${MODEL_PATH:-Qwen/Qwen3-Coder-Next}" \
    --port 8000 \
    --tensor-parallel-size "${TENSOR_PARALLEL_SIZE:-2}" \
    --max-model-len "${MAX_MODEL_LEN:-32768}" \
    --enable-auto-tool-choice \
    --tool-call-parser qwen3_coder \
    --trust-remote-code &

VLLM_PID=$!

echo "=== Starting application ==="
python /app/main.py
APP_EXIT=$?

kill $VLLM_PID 2>/dev/null || true
exit $APP_EXIT
