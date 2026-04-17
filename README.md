# Lab_docker

Pet project: run LLM inside Docker, generate a bash game, execute it automatically.

## What it does

1. Deploys [Qwen3-Coder-Next](https://huggingface.co/Qwen/Qwen3-Coder-Next) (80B MoE model) via vLLM
2. Sends a fixed prompt asking the model to write a rock-paper-scissors bash game
3. Saves the generated script and runs it inside the same container

## How to run

```bash
docker compose up --build
```

First build will take a while — the model weights (~80B params) are downloaded during image build.

## Requirements

- Docker with nvidia-container-toolkit
- NVIDIA GPU (2+ GPUs recommended, set `TENSOR_PARALLEL_SIZE=1` in docker-compose.yml for single GPU)

## Project structure

```
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
└── main.py
```

## Config

Environment variables in `docker-compose.yml`:

- `TENSOR_PARALLEL_SIZE` — number of GPUs (default: 2)
- `MAX_MODEL_LEN` — max context length (default: 32768, reduce if OOM)
