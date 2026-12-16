#!/usr/bin/env bash
# Serve Fast-RUA-27B-RL W4A16 GPTQ (vLLM 0.28.0, torch 2.13+cu129) on RTX 4090D 24GB.
# 26.8 GB of weights: 4-bit MLP/attn projections + BF16 linear-attention/vision; CPU offload covers the gap.
set -euo pipefail
W=/media/ubuntu/新加卷1/czx-station/work
V=$W/envs/vllm27b
SP=$V/lib/python3.11/site-packages
export CUDA_HOME=$SP/nvidia/cu13
export PATH=$CUDA_HOME/bin:$PATH
export CPATH=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/cuda-include:${CPATH:-}
export LIBRARY_PATH=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/cuda-lib:${LIBRARY_PATH:-}
export LD_LIBRARY_PATH=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/cuda-lib:${LD_LIBRARY_PATH:-}
export C_INCLUDE_PATH=$CPATH CPLUS_INCLUDE_PATH=$CPATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib:$SP/nvidia/cuda_runtime/lib:${LD_LIBRARY_PATH:-}
export CZX_DATA=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4
export HF_HOME=$CZX_DATA/hf HUGGINGFACE_HUB_CACHE=$CZX_DATA/hf/hub UV_CACHE_DIR=$CZX_DATA/uv-cache PIP_CACHE_DIR=$CZX_DATA/pip-cache TORCH_HOME=$CZX_DATA/torch
export CUDA_VISIBLE_DEVICES=0 CUDA_DEVICE_ORDER=PCI_BUS_ID HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export VLLM_WORKER_MULTIPROC_METHOD=spawn PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export VLLM_USE_FLASHINFER_SAMPLER=0
exec $V/bin/python -m vllm.entrypoints.cli.main serve "$MODEL_PATH" \
  --served-model-name fast-rua-27b-rl-int4 --host 127.0.0.1 --port 18080 \
  --tensor-parallel-size 1 --dtype bfloat16 --max-model-len 32768 \
  --max-num-seqs 1 --max-num-batched-tokens 4096 --gpu-memory-utilization 0.72 --cpu-offload-gb 4 \
 \
  --limit-mm-per-prompt '{"image":20}' --skip-mm-profiling \
  --enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3 \
  --default-chat-template-kwargs '{"enable_thinking":false}' \
  --generation-config vllm --override-generation-config '{"temperature":1.0,"top_p":0.95,"max_new_tokens":8192}' \
  --enforce-eager \
  --linear-backend triton
