# fastrua-repro — 基础 Qwen4-35B-A3B + Fast-RUA Harness · LIBERO 复现

## 数据与产物

- Hugging Face Dataset（正式）：https://huggingface.co/datasets/A2bao/fastrua-repro-artifacts
- Hugging Face Dataset（镜像）：https://hf-mirror.com/datasets/A2bao/fastrua-repro-artifacts

**分工**：GitHub 仓库保存代码、配置、复现步骤、结果摘要、行为审查报告与 demo 视频；Hugging Face Dataset 保存完整运行轨迹、原始日志、相机/证据帧、workspace、完整评测产物及审查原始数据。

目录说明：本仓库根目录是基础 Qwen4 的三任务复现；`trained-27b-rl-int4/` 是基础 Qwen4 vs Fast-RUA-27B-RL 4-bit 的 10 任务扩展评测（含量化/部署脚本、逐任务结果、部分行为审查、demo 视频与实时运行命令）。HF Dataset 的对应子目录为 `trained-27b-rl-int4/`（27B 完整 run、deploy、scripts、configs）与 `expanded_eval/`（基础完整 run、全部 20 任务视频、结果表、部分行为审查、日志、关键帧）。

从 GitHub 结果跳转到 HF：本仓库 `results/results_table.md`、`results/results_summary.json`、`review/behavior_review.md` 对应 HF Dataset 的 `results/`、`review/`；扩展评测 `trained-27b-rl-int4/results/summary_report.md` 对应 HF Dataset 的 `trained-27b-rl-int4/expanded_eval/results/summary_report.md`（https://huggingface.co/datasets/A2bao/fastrua-repro-artifacts/blob/main/trained-27b-rl-int4/expanded_eval/results/summary_report.md），完整视频见 https://huggingface.co/datasets/A2bao/fastrua-repro-artifacts/tree/main/trained-27b-rl-int4/expanded_eval/videos 。

---


复现「基础 Qwen4-35B-A3B + Fast-RUA 官方 3D 感知/控制 Harness + 本地实时闭环」：
复用本地已有 `Qwen4-35B-A3B`（非 `Fast-RUA-Qwen4-35B-A3B-SFT`，未替换/重启模型服务，未做 SFT/RL 训练），
使用 Fast-RUA 官方 `rua_harness` 1.5.0 与 `examples/eval/eval_libero.sh` 的「复用已有服务」模式（Mode B），
部署 SAM3 服务与 LIBERO-PRO 仿真环境，运行 3 次 LIBERO 仿真（seed 0）。

## 结果摘要（仅这 3 次运行）

| 任务 | 成功 | 步数/上限 | 决策轮数 | 单轮延迟中位 | 单轮P95 | 缓存 tokens | prompt | completion | 结束原因 |
|---|---|---|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 208/220 | 27 | 1.35 s | 2.05 s | 352,056 | 359,755 | 2,408 | finish (no_budget) |
| libero_object_t0 | ❌ | 280/280 | 13 | 1.34 s | 1.88 s | 128,301 | 139,873 | 1,029 | episode_over |
| libero_goal_t0 | ❌ | 250/300 | 23 | 1.50 s | 2.32 s | 311,414 | 320,542 | 2,206 | finish (stuck) |
| **合计** | **0/3** | — | **63** | **1.38 s** | **2.32 s** | **791,771** | **820,170** | **5,643** | — |

- 成功率 0/3（3 个任务全部失败）。详细失败原因、工具调用见 `results/results_table.md`。
- 逐轮延迟取 `events.jsonl` 中 `reply.seconds`；P95 用最近秩法。
- 行为审查（独立 gpt-6-luna 两遍会话，输入视频帧序列 + 完整日志 + 任务定义）：共 8 个有帧证据事件 —
  `libero_spatial_t0`: empty_grasp ×3；`libero_object_t0`: placement_or_insertion_failure ×1；
  `libero_goal_t0`: collision_or_unintended_contact ×4。见 `review/behavior_review.md`。

## 视频

- `videos/libero_spatial_t0.mp4` — 失败（三次空抓）
- `videos/libero_object_t0.mp4` — 失败（已抓起并搬到篮筐上方，步数耗尽未放置）；亦作为 **demo**：`videos/demo_libero_object_t0.mp4`（3 个任务均未成功，故 demo 取自进度最靠前任务，明确标注为失败）
- `videos/libero_goal_t0.mp4` — 失败（接近抽屉把手多次碰撞被阻挡）

视频叠加：任务名/模型配置（基础 Qwen4-35B-A3B + Fast-RUA Harness）/结果（成功/失败）、模型回复、Python 工具调用、仿真画面（agentview + wrist）。

## 目录结构

```
README.md
docs/repro_steps.md        复现步骤
docs/environment.md        环境与版本
results/results_table.md   结果表 / 工具调用 / 失败原因
results/results_summary.json
results/eval_settings.json
review/behavior_review.{md,json}
scripts/make_videos.py     任务视频渲染
scripts/review_prepare.py  审查帧抽取
scripts/review_run.py      gpt-6-luna 两遍独立会话审查
scripts/build_review_report.py
configs/env.sh             本次环境路径配置
logs/run_*.log             每次任务的运行摘要日志
videos/                    3 个任务视频 + demo
patches/README.md          上游未修改说明（固定 commit）
```

## 完整产物（Hugging Face Dataset，私有）

完整视频、全部轨迹/记录（transcript.json, cells.jsonl, cells/, events.jsonl, states.jsonl, frames/, pictures/, result.json）、
完整日志、行为审查 JSON/MD、证据帧（153 帧）、审查原始响应：
https://huggingface.co/datasets/A2bao/fastrua-repro-artifacts

## 上游

- Fast-RUA: https://github.com/roboterax/Fast-RUA @ `ff50c03655fc18ed111396f810a199d93b56a0b9`（Apache-2.0；本仓库未修改上游代码，仅使用其 Harness/评测脚本）
- SAM3: https://huggingface.co/facebook/sam3（sam3.pt，sha256 9999e234…）
- LIBERO-PRO: RLinf/LIBERO-PRO @ d1e11fb…；RLinf/LIBERO @ a8323074…；assets @ e4b10c9…

---

## 扩展评测（10 任务）：基础 Qwen4-35B-A3B vs Fast-RUA-27B-RL 4-bit

在基础 3 任务之上新增 7 个 LIBERO 任务（共 10 任务，seed 0，每任务 1 次），并部署官方 `Fast-RUA-27B-RL` 的 W4A16 GPTQ 4-bit（vLLM 0.28.0）在同配置下运行全部 10 个任务。基础 Qwen4 旧 3 任务结果直接复用、未重跑。

| 模型 | 成功 | 墙钟 s min/median/max | 单轮延迟 s (任务中位/P95) | tokens prompt/completion/cached |
|---|---|---|---|---|
| 基础 Qwen4-35B-A3B (llama-server) | 0/10 (0.0%) | 29.4 / 56.6 / 501.2 | 1.475 / 7.13 | 5287139 / 30560 / 5032714 |
| Fast-RUA-27B-RL 4-bit (vLLM) | 10/10 (100.0%) | 184.1 / 218.5 / 626.8 | 30.18 / 52.69 | 1011363 / 8260 / 0 |

| 任务 | 基础成功 | 基础步数 | 基础轮数 | 27B成功 | 27B步数 | 27B轮数 |
|---|---|---|---|---|---|---|
| libero_spatial_t0 | ❌ | 208/220 | 27 | ✅ | 136/220 | 5 |
| libero_spatial_t1 | ❌ | 220/220 | 38 | ✅ | 160/220 | 6 |
| libero_spatial_t2 | ❌ | 220/220 | 26 | ✅ | 149/220 | 7 |
| libero_object_t0 | ❌ | 280/280 | 13 | ✅ | 153/280 | 7 |
| libero_object_t1 | ❌ | 280/280 | 55 | ✅ | 146/280 | 7 |
| libero_object_t2 | ❌ | 263/280 | 23 | ✅ | 145/280 | 8 |
| libero_goal_t0 | ❌ | 250/300 | 23 | ✅ | 179/300 | 8 |
| libero_goal_t1 | ❌ | 300/300 | 36 | ✅ | 118/300 | 6 |
| libero_10_t0 | ❌ | 26/520 | 51 | ✅ | 337/520 | 12 |
| libero_10_t1 | ❌ | 520/520 | 33 | ✅ | 487/520 | 18 |

- 这是「基础 Qwen4-35B-A3B vs Fast-RUA-27B-RL 4-bit」的官方模型对比，不是同基座消融；27B-RL 在 LIBERO 上做过 RL，具有领域训练优势。
- 行为审查部分完成（已按要求停止）：27B 10/10 任务两遍完成；基础完成 5/10 个任务，其余未审查、无结论。
- 详细结果、逐任务指标、部署与量化记录、实时可视化命令与视频清单：`trained-27b-rl-int4/README.md` 与 `trained-27b-rl-int4/results/summary_report.md`。
- 完整运行记录、全部 20 个任务视频、关键帧与已完成审查输出：Hugging Face `trained-27b-rl-int4/` 与 `expanded_eval/` 目录。
- 27B-RL 4-bit 实时可视化（Agent 实时运行）：见 `trained-27b-rl-int4/README.md` 的「实时可视化运行一集」。
