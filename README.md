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

## P1 / P1b：把 goto/gripper 升级为可验证原子技能

数据全部来自本机 `Qwen4-35B-A3B`（llama-server，8080，未后训练）配 Fast-RUA 官方 harness，LIBERO-PRO，
seed 0，每任务 1 次。没有训练、没有改模型权重、没有改成功谓词/评估器/任务配置。

### 做了什么

| 轮次 | 改动 | 文件 |
|---|---|---|
| P1 | 五个可验证技能：`find_grounded` / `measure_verified` / `goto_guarded` / `grasp_verified` / `place_verified`；统一回执（obs_id、phase、target_id、status、pose、pose_error、gripper_state、measurement_quality、steps_used、failure_type、recovery_options、keyframe_ids）；C0–C7 阶段；失败签名（两次给建议、三次拒绝为 `NO_PROGRESS`）；剩余 30% 步数提示 | `benches/skills.py`、`benches/verified.py`、`benches/results.py`、`benches/libero/{host,proxy,session}.py`、`prompts/libero/{03_api,06_checking}.md` |
| P1b r2 | 放置瞄准：从指令解析目标语义与物体数，测量容器内底/壁高/开口或平面顶面，按被夹物体自身高度算 `place_pose`，报告 `lateral/vertical/orientation + inside/on`；一次 1–2 cm 定向修正 | `benches/place_aim.py` |
| P1b r3 | 验收按目标类型（容器看开口与内底/壁高关系，平面看是否贴面），取消固定 5 cm 纵向阈值；释放后重测的尺寸可信性检查；非放置任务（`goal_t0`）返回 `NOT_A_PLACEMENT` | 同上 |
| P1b r4 | 任务级 `objects_placed / n_objects`；上下文预算（图像 6 张 + 文本 40k 字符折叠）；宽物件的沿壁抓取；内底推断值不再用于判穿底（4 mm + 10 mm 滞回） | `benches/verified.py`、`runtime/{conversation,episode}.py` |

完整 diff 见 `patches/0001-p1-p1b-verified-skills-and-placement-aiming.patch`（13 个文件，含未跟踪的新文件，
可直接 `git apply` 到官方 Fast-RUA `ff50c036` 之上）。

### 四轮结果（10 任务，seed 0，各 1 次）

| 指标 | A：原 harness | P1 | P1b r2 | P1b r3 | P1b r4 |
|---|---|---|---|---|---|
| 严格成功 | 0/10 | 1/10 | 2/10 | 1/10 | 1/10 |
| 空抓率 | — | 16.7 % | 46.2 % | 26.7 % | 55.6 % |
| C6 与谓词一致率 | — | — | 60 % | 100 % (6/6) | 50 % (2/4) |
| 墙钟 min/med/max (s) | 29.4/56.6/501.2 | 21.8/61.1/113.1 | 15.5/25.6/146.4 | 21.6/31.2/146.7 | 16.1/39.1/441.0 |
| 单轮延迟 med/P95 (s) | 1.48/7.13 | 1.52/8.34 | 1.26/13.33 | 1.29/8.15 | 1.42/17.35 |
| 基础设施错误 | 0 | 0 | 1 | 1 | 0 |

各轮明细与逐任务表：`results/p1_b/`、`results/p1b_b3/`、`results/p1b_b5/`、`results/p1b_b6/`
（每个目录只有 `summary.md`、`summary.json` 与报告，不含逐 episode 记录）。

### 已知卡点

1. **宽碗超出夹爪行程（当前主要失败原因）。** 失败的碗宽 9–10 cm，Panda 夹爪张开 8 cm。从中心下爪两只
   指都在碗内，从沿下爪两只指都在壁外，闭合都夹空。已试并测量过四种下降策略（分段下降、短停后直下、
   侧移 2 cm、沿壁瞄准），没有一种能稳定抓住；这不是宏能修的，需要侧向水平夹持（新能力）或承认该夹爪
   抓不了这类碗。
2. **单次放置 ≠ 任务完成。** `libero_10_t0` 要把两件物体放进筐，第一件放得很准（1.1 cm）后耗尽步数抓
   第二件。r4 已加 `objects_placed / n_objects`，报告里单次放置成功率与任务完成率分开列。
3. **一致率样本太薄。** r3 的 100%（6/6）与 r4 的 50%（2/4）都不稳：判定样本只有 4–6 个，且
   `object_t2` 出现“成功但检查判 UNVERIFIED”（罐子弹进筐）。需要更多种子才能谈一致率。
4. **`goal_t0` 不是放置任务**（“打开中层抽屉”）。r4 已把上下文压到 15.6k tokens 让它能正常跑完，
   但它没有抽屉 affordance，仍会失败。

### P1c：两种壁面抓取（side_pinch / inside_expand）

**壁厚实测**（真实深度图回投影 + 碗沿圆拟合 + 16 个方位角切片测环宽，不是假设）：

| 碗 | 外径 | 拟合半径 | 壁厚中位 | IQR |
|---|---|---|---|---|
| black bowl (spatial_t0 T1) | 95.2 mm | 53.8 mm | **2.19 mm** | 1.78-2.32 |
| bowl (spatial_t0 T2) | 96.1 mm | 53.9 mm | **2.20 mm** | 1.91-2.70 |
| black bowl（重复采样） | 95.1 mm | 53.8 mm | **2.18 mm** | 1.78-2.32 |

三次独立采样相差 0.02 mm，置信度中高。据此 `D - 2t = 90.8 mm > 80 mm`：**内径 99 mm 对 80 mm 夹爪行程**，
内撑式无法同时压住两侧碗壁。

**侧抓**（水平接近、跨壁闭合、保持姿态抬升、视觉验证）在 `libero_spatial_t0` 上：
碗沿估计正常（半径 52.3 mm、壁厚 2.7 mm、可见弧 75%），但**腕部从 pitch 90 翻到 0 时抓取点漂移 50 mm**；
2.7 mm 的壁需要约 3 mm 定位精度，因此水平手爪放不到墙上。

**结论：当前夹爪/腕部配置下不可行**（不是物理不可行——换更宽行程的夹爪、能勾住薄壁的指型、或翻转后保持
位置的腕部都会改变这两个数）。按硬停止条件（两轮内 C4 视觉验证 <1/3，或主要失败为 IK/碰撞）：
实测 C4 = 0/2、主要失败为 `IK_FAIL`，**已停止，未跑新模式的 B 组，未进入 P2**。

**任务可完成性参照**：官方 `Fast-RUA-27B-RL` 4-bit 在**同样 10 个任务、同样 seed 0** 上为 **10/10 严格成功**，
说明这 10 个任务在本环境中可完成，基础模型的失败不是任务本身不可做。

明细：`results/p1c_poc/P1C_POC_REPORT.md`、`results/p1c_poc/summary.json`；增量 patch：
`patches/0002-p1c-side-pinch-and-inside-expand.patch`（叠在 0001 之上）。

**P2 / P3：已取消（2026-12-19）**。经与项目负责人确认，放弃 27B-RL 蒸馏与后续扩展，转向继续改进 P1（可验证原子技能）。27B teacher 权重、Qwen4 训练权重与 P2 数据已从工作站清理，保留 P1 结果与 SAM3 服务权重。

### 下一步计划（P1 方向）

1. 侧向水平夹持（手爪旋转 90° 从侧面捏碗壁），这是唯一能覆盖 9–10 cm 碗的方向；实现前先在同一三个
   spatial 任务上验证抓取率。
2. 任务级完成度接入决策：让 `place_verified` 的 `objects_placed / n_objects` 影响预算提示，避免把步数
   全花在第二件物体上。
3. 一致率需要配对多种子（每任务 3 seed）才有意义，单 seed 的 10 次只作筛查。
4. 以上作为 P1 后续方向；P2 / P3 已停止，不再采 teacher 数据或训练。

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
