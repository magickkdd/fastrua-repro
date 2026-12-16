#!/usr/bin/env python3
"""Detailed per-task metrics table for expanded eval (base Qwen4 vs Fast-RUA-27B-RL 4-bit)."""
import json
from pathlib import Path

D = Path("/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4")
EV = D / "results/expanded_eval"
cmp = json.loads((EV / "comparison.json").read_text())
TASKS = cmp["tasks"]
MODELS = [("base_qwen4", "基础 Qwen4-35B-A3B (llama-server)"),
          ("trained_27b_rl_int4", "Fast-RUA-27B-RL 4-bit (vLLM)")]

lines = ["# Expanded eval — per-task metrics (10 LIBERO tasks, seed 0)\n"]
for key, label in MODELS:
    eps = cmp[key]["episodes"]
    lines.append(f"## {label}\n")
    lines.append("| task | success | score | steps/limit | turns | episode wall s | reply latency median s | reply latency P95 s | tool/sim s | prompt tok | completion tok | cached tok | end | tool calls |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in TASKS:
        e = eps.get(t)
        if not e:
            lines.append(f"| {t} | - | - | - | - | - | - | - | - | - | - | - | - | - |"); continue
        tok = e["tokens"]
        calls = e.get("robot_calls") or {}
        calls_s = ", ".join(f"{k}:{v}" for k, v in sorted(calls.items())) or "-"
        lines.append(f"| {t} | {'✅' if e['success'] else '❌'} | {'1' if e['success'] else '0'} | {e['step']}/{e['step_limit']} | "
                     f"{e['turns']} | {e['wall_s']} | {e['lat_median']} | {e['lat_p95']} | {e['tool_time_s']} | "
                     f"{tok['prompt']} | {tok['completion']} | {tok['cached']} | {e['end']} | {calls_s} |")
    lines.append("")
(EV / "results_table.md").write_text("\n".join(lines) + "\n")
print("wrote", EV / "results_table.md")
