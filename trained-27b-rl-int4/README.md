# Fast-RUA 复现 — 基础 Qwen4-35B-A3B vs Fast-RUA-27B-RL 4-bit（LIBERO 10 任务, seed 0）

本目录是 **openrua-repro / Fast-RUA** 复现的第二阶段：在同一官方 Fast-RUA Harness、SAM3 服务与 LIBERO 仿真环境下，对比
基础 `Qwen4-35B-A3B`（本地 llama-server，未后训练）与官方后训练 checkpoint `Fast-RUA-27B-RL` 的 4-bit（W4A16 GPTQ）部署。
共 20 次运行：2 模型 × 10 个 LIBERO 任务（seed 0，每任务 1 次）。未做 SFT/RL 训练，未更换任务或 checkpoint。

> **注意**：这是「基础 Qwen4-35B-A3B vs Fast-RUA-27B-RL 4-bit」的对比，不是同基座消融；`Fast-RUA-27B-RL` 是在 LIBERO 上做过 RL 的官方模型，具有领域训练优势。

## 结果汇总（10 任务 / 模型）

| 模型 | 成功 | 95% CI (Wilson) | 墙钟 s min/median/max | 单轮推理延迟 s (任务中位/P95) | tokens prompt / completion / cached |
|---|---|---|---|---|---|
| 基础 Qwen4-35B-A3B (llama-server) | 0/10 (0.0%) | [0.0, 0.2775] | 29.4 / 56.6 / 501.2 | 1.475 / 7.13 | 5287139 / 30560 / 5032714 |
| Fast-RUA-27B-RL 4-bit (vLLM) | 10/10 (100.0%) | [0.7225, 1.0] | 184.1 / 218.5 / 626.8 | 30.18 / 52.69 | 1011363 / 8260 / 0 |

## 逐任务对照

| 任务 | 基础成功 | 基础步数/上限 | 基础轮数 | 基础结束 | 27B成功 | 27B步数/上限 | 27B轮数 | 27B结束 |
|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 208/220 | 27 | finish | ✅ | 136/220 | 5 | episode_over |
| libero_spatial_t1 | ❌ | 220/220 | 38 | episode_over | ✅ | 160/220 | 6 | episode_over |
| libero_spatial_t2 | ❌ | 220/220 | 26 | episode_over | ✅ | 149/220 | 7 | episode_over |
| libero_object_t0 | ❌ | 280/280 | 13 | episode_over | ✅ | 153/280 | 7 | episode_over |
| libero_object_t1 | ❌ | 280/280 | 55 | episode_over | ✅ | 146/280 | 7 | episode_over |
| libero_object_t2 | ❌ | 263/280 | 23 | finish | ✅ | 145/280 | 8 | episode_over |
| libero_goal_t0 | ❌ | 250/300 | 23 | finish | ✅ | 179/300 | 8 | episode_over |
| libero_goal_t1 | ❌ | 300/300 | 36 | episode_over | ✅ | 118/300 | 6 | episode_over |
| libero_10_t0 | ❌ | 26/520 | 51 | gateway_error | ✅ | 337/520 | 12 | episode_over |
| libero_10_t1 | ❌ | 520/520 | 33 | episode_over | ✅ | 487/520 | 18 | episode_over |

完整逐任务指标（墙钟、单轮延迟 median/P95、工具+仿真时间、tokens、工具调用计数）见 `results/results_table.md` 与 `results/summary_report.md`。

## 行为审查（部分完成，已按指示停止）

2026-12-16 收到指示停止全部行为审查工作（pass1/pass2、帧证据复核与重试），不再补做或重审。仅保留已完成两遍独立会话审查的结果：
- `Fast-RUA-27B-RL 4-bit`：全部 10 个任务两遍完成。
- 基础 `Qwen4-35B-A3B`：已完成 5 个任务（libero_spatial_t1、libero_spatial_t2、libero_object_t1、libero_object_t2、libero_goal_t1）；其余 5 个任务（spatial_t0、object_t0、goal_t0、10_t0、10_t1）**未审查、无结论**。

详见 `review_partial/behavior_review_partial.md` / `.json` 与每日任务 `review_partial/*_pass2.json`。未审查任务不生成行为审查结论。

## 部署与量化记录

- 官方 checkpoint：ModelScope `haodong123/Fast-RUA-27B-RL@master`，revision `8a223c4803cea925b28d26334f27de504bcc4a06`（BF16；HF 镜像 `5b1079a212feeb20c649c516d46acc64227d5a44`），分片 sha256 已校验。
- 量化：W4A16 GPTQ（llmcompressor 0.15.1a20261106 + compressed-tensors 0.20.2a20261103 + transformers 5.27.1 + torch 2.13.0+cu129）。ignore: lm_head、embed_tokens、visual.*、conv1d、norm、in_proj_a/b、A_log、dt_bias；`actorder=None`。校准数据为 24 张**非评测任务**的真实 LIBERO 图像（`libero_spatial_swap_t5`、`libero_goal_task_t7`、`libero_object_swap_t4`、`libero_10_swap_t3`），不来自这 10 个评测任务。
- 推理服务：vLLM 0.28.0+cu129，`--served-model-name fast-rua-27b-rl-int4`，端口 18080，`--dtype bfloat16 --max-model-len 32768 --max-num-seqs 1 --max-num-batched-tokens 4096 --gpu-memory-utilization 0.72 --cpu-offload-gb 4 --enforce-eager --linear-backend triton`；`--enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3`；`enable_thinking=false`；`temperature=1.0, top_p=0.95, max_new_tokens=8192`；`--limit-mm-per-prompt image:20`。
- Harness 评测配置：`deep=true`（depth=true）、`max_turns=60`、`budget_s=1800`、`images_max=20`、`images_low=14`、上下文 32k、非思考模式、`SPEC_METHOD=none`。
- 显存：RTX 4090D 24GB；基础 Qwen4 与 27B-RL 不同时驻留 GPU；实际 vLLM 运行约 20.4 GB 显存 + 4 GB CPU offload。
- 运行脚本：`deploy/serve_27b_rl_int4.sh`、`deploy/quantize_gptq_w4a16.py`、`deploy/download_checkpoint.py`、`deploy/capture_calib.py`、`deploy/finish_concat.py`。

## 视频与图片

GitHub 中保存代表性 demo 视频（`videos/demo/`）与关键帧图片（`images/`）；**全部 20 个任务的完整视频**见 Hugging Face Dataset 的 `trained-27b-rl-int4/videos/` 与 `expanded_eval/videos/`。

| GitHub demo 视频 | 内容 |
|---|---|
| `videos/demo/27b_rl_int4_libero_spatial_t0_success.mp4` | 27B-RL 4-bit，libero_spatial_t0，成功（5 轮） |
| `videos/demo/27b_rl_int4_libero_10_t0_success.mp4` | 27B-RL 4-bit，libero_10_t0，成功（12 轮） |
| `videos/demo/base_qwen4_libero_spatial_t1_fail.mp4` | 基础 Qwen4，libero_spatial_t1，失败（220/220） |
| `videos/demo/base_qwen4_libero_10_t0_gateway_error.mp4` | 基础 Qwen4，libero_10_t0，失败（gateway_error） |

视频叠加风格沿用第一阶段：任务名/模型配置/结果（成功/失败）+ 模型回复 + Python 工具代码 + 仿真画面。

## 实时可视化运行一集（直接复制执行）

下面命令启动真实 MuJoCo 仿真窗口并实时执行一集（Agent 实时运行，不是播放 MP4；不使用 `--headless`/离屏渲染）。使用当前运行中的 `fast-rua-27b-rl-int4` vLLM 服务（18080）与 SAM3 服务（18300）。

```bash
cd /media/ubuntu/新加卷1/czx-station/Fast-RUA && \
export RUA_HARNESS_ENV=/media/ubuntu/新加卷1/czx-station/work/env.sh \
  API_BASE=http://127.0.0.1:18080/v1 MODEL=fast-rua-27b-rl-int4 OPENAI_API_KEY=local-eval \
  DISPLAY="${DISPLAY:?请先在 MobaXterm 开启 X11 Forwarding 并确保 DISPLAY 已设置}" \
  PYTHONPATH="harness/src${PYTHONPATH:+:$PYTHONPATH}" && \
/media/ubuntu/新加卷1/czx-station/work/envs/policy/bin/python /media/ubuntu/新加卷1/czx-station/work/tools/live_run.py \
  --bench libero --task libero_spatial_t0 --seed 0 --profile libero \
  --python /media/ubuntu/新加卷1/czx-station/Fast-RUA/harness/.venvs/bench-libero/bin/python \
  --env-file /media/ubuntu/新加卷1/czx-station/work/env_live_libero.sh \
  --out /media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/results/live_demo \
  --set api=openai --set api_base=http://127.0.0.1:18080/v1 --set model=fast-rua-27b-rl-int4 \
  --set sam3_url=http://127.0.0.1:18300 --set responses=false --set stream=false --set reasoning_effort= \
  --set depth=true --set max_turns=60 --set budget_s=1800 --set images_max=20 --set images_low=14
```
- 类型：**Agent 实时运行**（模型实时决策，不是回放）。
- 默认任务：`libero_spatial_t0`（seed 0），27B-RL 成功任务、最终配置。
- X11：MobaXterm 需开启 X11 Forwarding（DISPLAY 由 MobaXterm 注入；命令不写死 `DISPLAY=:1`）。
- 关闭：仿真窗口内按 Esc/Q 或点窗口 X 关闭；episode 结束后窗口会保留到手动关闭；终端 Ctrl+C 终止。

## 复现评测命令

```bash
# 27B-RL 10 任务（需先启动 deploy/serve_27b_rl_int4.sh 的 vLLM 服务）
bash /media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/scripts/run_trained10.sh
# 基础 Qwen4 的 7 个新增任务（需先恢复 llama-server 8080 服务）
bash /media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4/scripts/run_base7.sh
```

## 目录结构

```
trained-27b-rl-int4/
  README.md
  deploy/          量化/下载/校准/服务脚本 (serve_27b_rl_int4.sh, quantize_gptq_w4a16.py, ...)
  scripts/         评测/统计/视频/审查脚本
  configs/         数据目录与缓存环境配置
  results/         summary_report.{md,json}, comparison.{md,json}, results_table.md
  expanded_eval/   同上结果与脚本副本（便于从根 README 直达）
  review_partial/  部分行为审查结果（仅已完成任务；未审查任务无结论）
  videos/demo/     4 个代表性 demo 视频
  images/          demo 关键帧图片
  live/            live_run.py, env_live_libero.sh（实时可视化入口）
```

## Hugging Face Dataset（私有）

完整产物：https://huggingface.co/datasets/A2bao/fastrua-repro-artifacts

`trained-27b-rl-int4/` 目录内容清单：
- `runs/`：27B-RL 10 个任务的完整原始记录（result.json、transcript.json、events.jsonl、states.jsonl、cells.jsonl、cells/、frames/、pictures/、prompt.md、server.log、video.mp4）
- `videos/`：27B-RL 10 个任务的完整视频
- `expanded_eval/base_qwen4/runs/`：基础 Qwen4 新增 7 个任务的完整记录
- `expanded_eval/videos/`：全部 20 个任务完整视频（基础 10 + 27B 10）
- `expanded_eval/results/`：summary_report、comparison、results_table（JSON + Markdown）
- `review/`：仅已完成的行为审查输出（27B 10 个任务 + 基础 5 个任务；未审查任务不包含结论）
- `logs/`、`scripts/`、`configs/`：运行日志、脚本与配置
- `frames/`：已审查任务的关键帧（部分审查）

## 上游

- Fast-RUA: https://github.com/roboterax/Fast-RUA @ `ff50c03655fc18ed111396f810a199d93b56a0b9`（未修改上游代码）
- Fast-RUA-27B-RL: https://www.modelscope.cn/models/haodong123/Fast-RUA-27B-RL

