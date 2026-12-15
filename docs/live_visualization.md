# 实时可视化运行一集任务（Fast-RUA / 基础 Qwen4-35B-A3B）

入口：`scripts/live_run.py`（外层，复用官方 `rua_harness.benches.run`）+ `scripts/live_server.py`
（新增的 LIBERO 仿真服务模块：真实 MuJoCo 被动查看器窗口，每个控制步 `viewer.sync()`）。
仿真器 env-file `configs/env_live_libero.sh` 设 `MUJOCO_GL=glfw`（代替 EGL 离屏）。

- 类型：**Agent 实时运行**（Qwen4-35B-A3B 8080 服务实时决策；不是动作回放）
- 默认任务：`libero_object_t0`, seed 0（正式 3 次运行中该任务为代表性失败任务：280/280 步数耗尽；
  正式结果不变，见 `results/results_table.md`）
- 需要 X11：MobaXterm 开启 X11 Forwarding；命令里 `export DISPLAY="${DISPLAY:-:1}"`。
- 关闭：窗口内按 Esc / Q 或点 X 关闭；episode 结束后窗口会保留直到手动关闭；或终端 Ctrl+C。
- 记录输出到 `work/live_view/<task>_s0-<time>/`（与原 3 次结果分离）。
