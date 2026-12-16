# Data-path env for fastrua-27b-rl-int4 (all large writes land on /media/ubuntu/新加卷1 = nvme0n1p5)
export CZX_DATA=/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4
export HF_HOME=$CZX_DATA/hf
export HUGGINGFACE_HUB_CACHE=$CZX_DATA/hf/hub
export UV_CACHE_DIR=$CZX_DATA/uv-cache
export PIP_CACHE_DIR=$CZX_DATA/pip-cache
export TORCH_HOME=$CZX_DATA/torch
