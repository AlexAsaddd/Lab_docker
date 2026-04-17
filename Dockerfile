FROM vllm/vllm-openai:latest

# System deps for bash game execution
RUN apt-get update && apt-get install -y --no-install-recommends bash && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir requests

# Download model weights at build time (cache-friendly layer)
# Uses huggingface_hub which is already installed in vllm image
RUN python -c "\
from huggingface_hub import snapshot_download; \
snapshot_download('Qwen/Qwen3-Coder-Next', local_dir='/models/Qwen3-Coder-Next')"

WORKDIR /app
COPY main.py .
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# Override model path to local copy so vLLM doesn't re-download
ENV MODEL_PATH=/models/Qwen3-Coder-Next

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
