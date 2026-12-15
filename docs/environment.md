# 环境与版本

- 主机: Ubuntu 22.04, Intel i9-14900K, 125 GB RAM, NVIDIA GeForce RTX 4090D 24 GB
- GPU 驱动: 535.309.01 (CUDA 12.2), 未升级驱动
- 模型服务（复用，不重启）: llama-server (llama.cpp), `MODEL=Qwen4-35B-A3B`, GGUF Q4_K Medium, n_ctx=32768, 多模态 (text+image), OpenAI Chat Completions @ `http://127.0.0.1:8080/v1`; 约占 12.9 GB 显存
- Fast-RUA 仓库: https://github.com/roboterax/Fast-RUA @ `ff50c03655fc18ed111396f810a199d93b56a0b9` (2026-12-15); 未修改上游代码
- Harness: `rua_harness` 1.5.0（`harness/src`），Python 3.11.18
- Harness/SAM3 policy 环境: numpy 1.26.4, opencv-python-headless 4.11.0.86, pillow 13.0.0, httpx 0.28.1, PyYAML 6.0.3, websockets 17.3, msgpack 1.2.3, torch 2.10.0+cu128, torchvision 0.25.0, sam3 0.1.4, timm 1.0.32
- SAM3 checkpoint: `sam3.pt`（facebook/sam3，取自 ModelScope 镜像 facebook/sam3），sha256 `9999e2341ceef5e136daa386eecb55cb414446a00ac2b55eb2dfd2f7c3cf8c9e`，3,450,062,241 字节；SAM3 服务 bf16 权重 763.6M 值，GPU 常驻约 2.9 GB
- SAM3 BPE 词表: `bpe_simple_vocab_16e6.txt.gz` 来自 OpenAI CLIP 公共地址
- LIBERO 仿真环境: Python 3.11；rpent-libero 0.2.0（RLinf/LIBERO @ a8323074d93a09e32bd898630a70531b1f51bc77），rpent-liberopro 0.2.0（RLinf/LIBERO-PRO @ d1e11fb181b8544487d27742c0caa3a4d46452ad），robosuite 1.5.2, mujoco 3.3.0, gym 0.26.2, bddl 3.6.0, numpy 1.26.4, torch 2.7.1+cpu
- LIBERO-PRO assets: RLinf/LIBERO-PRO-assets @ e4b10c9adc5735c9c8776917527178e693ef10b3
- 渲染: EGL (MUJOCO_GL=egl), agentview + wrist 512×512
- 评测设置: profile=libero, depth=true, api=openai, stream=false, reasoning_effort="", max_turns=60, budget_s=1800, images_max=20, images_low=14（官方 eval_libero.sh 默认）
