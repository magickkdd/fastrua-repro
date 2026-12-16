#!/usr/bin/env python3
import json
from pathlib import Path
D = Path("/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4")
CATS = ["empty_grasp","drop_or_slip","placement_or_insertion_failure",
        "free_arm_irrelevant_motion","unplanned_handover",
        "collision_or_unintended_contact","other_visible_failure"]
TASKS = ["libero_spatial_t0","libero_spatial_t1","libero_spatial_t2",
         "libero_object_t0","libero_object_t1","libero_object_t2",
         "libero_goal_t0","libero_goal_t1","libero_10_t0","libero_10_t1"]
MODELS = [("base_qwen4","Qwen4-35B-A3B (base)", D/"review/base_qwen4"),
          ("trained_27b_rl_int4","Fast-RUA-27B-RL 4-bit", D/"review/trained_27b_rl_int4")]
out = {"meta": {"reviewer_model":"gpt-6-luna","provider":"spacetime","wire_api":"responses",
                "reasoning_effort":"medium",
                "method":"two fresh stateless sessions per video (pass1 events, pass2 frame-evidence verification)"},
       "models": {}, "totals": {}}
md = ["# Behavior review — expanded eval (10 tasks, seed 0)\n",
      "独立 gpt-6-luna 两遍会话（provider spacetime, Responses API, effort medium；未提供主 Agent 总结）。",
      "无帧证据的事件删除，证据不足者列入 uncertain 且不计入。\n"]
for key, label, root in MODELS:
    per = {}
    for t in TASKS:
        p = root/"raw"/f"{t}_pass2.json"
        if not p.exists(): per[t] = None; continue
        d = json.loads(p.read_text())
        counts = {c: int((d.get("counts") or {}).get(c,0)) for c in CATS}
        per[t] = {"total": d.get("total", len(d.get("verified_events",[]))), "counts": counts,
                  "process_summary": d.get("process_summary",""),
                  "events": d.get("verified_events",[]), "uncertain": d.get("uncertain",[]),
                  "deleted": d.get("deleted_candidates",[])}
    tot = {c: sum((per[t]["counts"][c] if per[t] else 0) for t in TASKS) for c in CATS}
    tot["total"] = sum((per[t]["total"] if per[t] else 0) for t in TASKS)
    out["models"][key] = {"label": label, "per_task": per, "totals": tot}
    md.append(f"## {label}\n")
    md.append("| task | " + " | ".join(CATS) + " | total |")
    md.append("|---|" + "---|"*(len(CATS)+1))
    for t in TASKS:
        e = per[t]
        if e is None: md.append(f"| {t} | " + " | ".join(["-"]*(len(CATS)+1)) + " |"); continue
        md.append(f"| {t} | " + " | ".join(str(e["counts"][c]) for c in CATS) + f" | {e['total']} |")
    md.append(f"| **total** | " + " | ".join(str(tot[c]) for c in CATS) + f" | {tot['total']} |")
    md.append("")
base = out["models"]["base_qwen4"]["totals"]; tr = out["models"]["trained_27b_rl_int4"]["totals"]
md.append("## Side-by-side totals\n")
md.append("| event | base Qwen4 | 27B-RL 4-bit |")
md.append("|---|---|---|")
for c in CATS+["total"]:
    md.append(f"| {c} | {base[c]} | {tr[c]} |")
out["totals"] = {"base_qwen4": base, "trained_27b_rl_int4": tr}
(D/"results/expanded_eval/behavior_review.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
(D/"results/expanded_eval/behavior_review.md").write_text("\n".join(md)+"\n")
print("OK", json.dumps({"base": base, "trained": tr}, ensure_ascii=False))
