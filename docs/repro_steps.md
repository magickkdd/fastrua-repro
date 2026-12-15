# 复现步骤（基础 Qwen4-35B-A3B + Fast-RUA Harness，LIBERO 3 任务）

> 仅在远程工作站（Linux, RTX 4090D 24GB）执行；未做 SFT/RL，未下载训练数据，未使用 Docker，未升级驱动。

1. 克隆官方仓库并固定 commit：
   ```bash
   git clone https://github.com/roboterax/Fast-RUA.git && cd Fast-RUA
   git checkout ff50c03655fc18ed111396f810a199d93b56a0b9
   ```
2. Harness policy / SAM3 Python 环境（Python 3.11）：安装 `harness/requirements.txt`（numpy 1.26.4, opencv-python-headless 4.11.0.86, pillow 13.0.0, httpx 0.28.1, PyYAML 6.0.3, websockets 17.3, msgpack 1.2.3），另装 torch 2.10.0+cu128、torchvision 0.25.0、`sam3==0.1.4`、timm、psutil、certifi/httpcore/sniffio 等；把 `bpe_simple_vocab_16e6.txt.gz` 放到 `site-packages/assets/`。
3. 部署 SAM3 服务（复用已有 Qwen 服务，GPU 0 共享；显存剩余约 11 GB，SAM3 占约 2.9 GB）：
   ```bash
   export SAM3_PYTHON=<policy python>
   export SAM3_CHECKPOINT_PATH=<sam3.pt>
   bash harness/scripts/sam3_service.sh start 0 18300
   curl -s http://127.0.0.1:18300/health
   ```
4. 部署 LIBERO 仿真环境（Python 3.11）：
   ```bash
   BASE_PY=python3.11 HF_ENDPOINT=https://hf-mirror.com PIP_INDEX=https://mirrors.aliyun.com/pypi/simple/ \
     bash harness/scripts/setup/setup_libero.sh
   ```
   生成 `harness/.venvs/bench-libero` 与 `harness/.bench-data/libero-pro/env.sh`。
5. 官方评测脚本「复用已有服务」模式（Mode B，不设 MODEL_PATH），3 个任务依次运行（seed 0）：
   ```bash
   export RUA_HARNESS_ENV=<env.sh>   # 设置 RUA_HARNESS_PYTHON / SAM3_PYTHON / SAM3_CHECKPOINT_PATH / RUA_HARNESS_LIBERO_PYTHON
   export OPENAI_API_KEY=<key>       # 仅环境变量，由已有 Qwen 服务的调用方使用
   export API_BASE=http://127.0.0.1:8080/v1
   export MODEL=Qwen4-35B-A3B
   export SEED=0 OUT_DIR=<out>
   for TASK in libero_spatial_t0 libero_object_t0 libero_goal_t0; do TASK=$TASK bash examples/eval/eval_libero.sh; done
   ```
   每个任务的记录目录包含 `result.json`、`transcript.json`、`cells.jsonl`、`cells/NNN.py`、`events.jsonl`、`states.jsonl`、`pictures/`、`frames/`、`prompt.md`、`server.log`。
6. 视频：`scripts/make_videos.py <record_dir>...` 用保存的 `pictures/`+`frames/`、模型回复与 Python 代码逐单元渲染 1600×900 MP4（各任务 1 个；`videos/demo_libero_object_t0.mp4` 为进度最靠前任务的 demo，标注为失败，因为 3 个任务均未成功）。
7. 行为审查（独立 gpt-6-luna 会话，spacetime Responses API，reasoning medium）：`scripts/review_prepare.py` 按时间戳从视频抽固定间隔帧+每次动作前后关键帧；`scripts/review_run.py` 两遍全新无状态会话（Pass1 逐事件记录 → Pass2 独立复核计数）；`scripts/build_review_report.py` 输出 `review/behavior_review.{json,md}`。API key 仅通过环境变量 `SPACETIME_API_KEY` 注入。
