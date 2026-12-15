# 上游代码与补丁

- 上游 Fast-RUA 仓库: https://github.com/roboterax/Fast-RUA @ `ff50c03655fc18ed111396f810a199d93b56a0b9`（Apache-2.0）。
- 本次复现 **未修改上游代码**，直接使用官方 `harness/`（`rua_harness` 1.5.0）与 `examples/eval/eval_libero.sh`。
- 新增脚本见 `scripts/`（视频渲染、审查帧抽取、两遍独立会话审查、报告与上传构建），仅为复现/审计产物，不改变 harness 行为。
- SAM3: https://huggingface.co/facebook/sam3 ; LIBERO-PRO: https://github.com/RLinf/LIBERO-PRO @ `d1e11fb181b8544487d27742c0caa3a4d46452ad` ; RLinf/LIBERO: https://github.com/RLinf/LIBERO @ `a8323074d93a09e32bd898630a70531b1f51bc77`。
