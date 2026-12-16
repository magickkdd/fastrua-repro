#!/usr/bin/env python3
"""Unified 20-task summary report with per-task metrics and partial behavior-review annex."""
import json, math, statistics
from pathlib import Path

D = Path("/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4")
EV = D / "results/expanded_eval"
TASKS = ["libero_spatial_t0","libero_spatial_t1","libero_spatial_t2",
         "libero_object_t0","libero_object_t1","libero_object_t2",
         "libero_goal_t0","libero_goal_t1","libero_10_t0","libero_10_t1"]
MODELS = [("base_qwen4","基础 Qwen4-35B-A3B (llama-server)"),
          ("trained_27b_rl_int4","Fast-RUA-27B-RL 4-bit (vLLM)")]
CATS = ["empty_grasp","drop_or_slip","placement_or_insertion_failure",
        "free_arm_irrelevant_motion","unplanned_handover",
        "collision_or_unintended_contact","other_visible_failure"]

def p95(v):
    s=sorted(v); return s[max(0,math.ceil(0.95*len(s))-1)] if s else None


def wilson(k,n,z=1.96):
    if n==0: return (0.0,0.0)
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return (max(0.0,c-h),min(1.0,c+h))

def find_rec(root,t):
    hits=sorted(root.glob(f"{t}_s0-*"))
    for h in reversed(hits):
        if (h/"result.json").exists(): return h
    return None

def episode(rec):
    r=json.loads((rec/"result.json").read_text())
    ev=[json.loads(l) for l in (rec/"events.jsonl").read_text().splitlines() if l.strip()]
    reps=[e for e in ev if e.get("kind")=="reply"]
    lat=[e["seconds"] for e in reps if e.get("seconds") is not None]
    tok={"prompt":0,"completion":0,"cached":0,"reasoning":0}
    for e in reps:
        u=e.get("usage") or {}
        for k in tok: tok[k]+=int(u.get(k,0) or 0)
    tool_t=[e.get("s",0.0) for e in ev if e.get("kind")=="tool_call_timing"]
    return {"task":r["task"],"success":bool(r["success"]),"step":r.get("step"),"step_limit":r.get("step_limit"),
            "turns":r.get("turns"),"end":r.get("end"),"wall_s":r.get("seconds"),"open_s":r.get("open_s"),
            "lat_median":round(statistics.median(lat),3) if lat else None,
            "lat_p95":round(p95(lat),3) if lat else None,
            "tokens":tok,"tool_time_s":round(sum(tool_t),2),
            "robot_calls":r.get("robot_calls") or {},"errors":r.get("errors") or [],
            "record":str(rec)}

base_root = Path("/media/ubuntu/新加卷1/czx-station/work/eval_libero")  # symlink; old 3
base_new = EV/"base_qwen4"
tr_root = EV/"trained_27b_rl_int4"

rows={}
for key,label in MODELS:
    rows[key]={}
    for t in TASKS:
        if key=="base_qwen4" and t in ("libero_spatial_t0","libero_object_t0","libero_goal_t0"):
            rec=find_rec(base_root,t)
        elif key=="base_qwen4":
            rec=find_rec(base_new,t)
        else:
            rec=find_rec(tr_root,t)
        rows[key][t]=episode(rec) if rec else None

summary={}
md=["# Fast-RUA 复现 — 扩展评测汇总（基础 Qwen4 vs Fast-RUA-27B-RL 4-bit）\n",
    "共 20 个 LIBERO 任务运行（2 模型 × 10 任务，seed 0，每任务 1 次）。行为审查仅部分完成：27B 全部 10 个任务两遍完成；基础仅 libero_spatial_t1、libero_spatial_t2 两遍完成，其余未审查（本次停止行为审查，不再补做）。\n"]
for key,label in MODELS:
    eps=[e for e in rows[key].values() if e]
    n=len(eps); k=sum(1 for e in eps if e["success"])
    lo,hi=wilson(k,n)
    walls=[e["wall_s"] for e in eps if e["wall_s"] is not None]
    lat=[e["lat_median"] for e in eps if e["lat_median"] is not None]
    lats=[e["lat_p95"] for e in eps if e["lat_p95"] is not None]
    tok={kk:sum(e["tokens"][kk] for e in eps) for kk in ("prompt","completion","cached")}
    summary[key]={"n":n,"success":k,"rate":round(k/n,4) if n else None,
                  "ci":[round(lo,4),round(hi,4)],
                  "wall":{"min":min(walls) if walls else None,"median":round(statistics.median(walls),1) if walls else None,"max":max(walls) if walls else None},
                  "lat_median":round(statistics.median(lat),3) if lat else None,
                  "lat_p95":round(p95(lats),3) if lats else None,
                  "tokens":tok}
    md.append(f"## {label}\n")
    md.append(f"- 任务级成功率: **{k}/{n} ({round(k/n*100,1)}%)** 95% CI [{lo:.4f}, {hi:.4f}]")
    md.append(f"- 耗时 s: min {summary[key]['wall']['min']} / median {summary[key]['wall']['median']} / max {summary[key]['wall']['max']}")
    md.append(f"- 单轮推理延迟 s (任务中位): median {summary[key]['lat_median']} / P95 {summary[key]['lat_p95']}")
    md.append(f"- tokens: prompt {tok['prompt']} / completion {tok['completion']} / cached {tok['cached']}\n")
    md.append("| 任务 | 成功 | 分数 | 步数/上限 | 决策轮数 | 墙钟 s | 单轮延迟中位 s | 单轮P95 s | 工具+仿真 s | prompt tok | completion tok | cached tok | 结束原因 | 记录目录 |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in TASKS:
        e=rows[key][t]
        if not e: md.append(f"| {t} | - | - | - | - | - | - | - | - | - | - | - | - | - |"); continue
        tok=e["tokens"]
        md.append(f"| {t} | {'✅' if e['success'] else '❌'} | {'1' if e['success'] else '0'} | {e['step']}/{e['step_limit']} | "
                  f"{e['turns']} | {e['wall_s']} | {e['lat_median']} | {e['lat_p95']} | {e['tool_time_s']} | "
                  f"{tok['prompt']} | {tok['completion']} | {tok['cached']} | {e['end']} | {e['record'].split('/')[-1]} |")
    md.append("")

# side-by-side task table
md.append("## 双模型逐任务对照\n")
md.append("| 任务 | 基础成功 | 基础步数 | 基础轮数 | 27B成功 | 27B步数 | 27B轮数 | 27B结束 |")
md.append("|---|---|---|---|---|---|---|---|")
for t in TASKS:
    b=rows["base_qwen4"][t]; r=rows["trained_27b_rl_int4"][t]
    def g(e,key):
        return str(e[key]) if e and e.get(key) is not None else "-"
    md.append(f"| {t} | {'✅' if b and b['success'] else '❌'} | {g(b,'step')}/{g(b,'step_limit')} | {g(b,'turns')} | "
              f"{'✅' if r and r['success'] else '❌'} | {g(r,'step')}/{g(r,'step_limit')} | {g(r,'turns')} | {g(r,'end')} |")

# behavior review annex (partial only)
md.append("\n## 行为审查（仅部分任务；已按指示停止，不再补做/重审）\n")
md.append("固定事件类别与两遍独立会话审查仅对下列任务完成；未审查任务**无结论**，不生成行为审查结果。\n")
rev_rows=[]
for key,label in MODELS:
    rev_root=D/"review"/key
    done=[]; 
    for t in TASKS:
        p=rev_root/"raw"/f"{t}_pass2.json"
        if not p.exists(): continue
        d=json.loads(p.read_text()); c=d.get("counts") or {}
        done.append((t,{kk:int(c.get(kk,0)) for kk in CATS},d.get("total",0),d.get("process_summary","")))
    md.append(f"### {label} — 已审查任务: {', '.join(t for t,_,_,_ in done) if done else '无'}\n")
    md.append("| 任务 | " + " | ".join(CATS) + " | total |")
    md.append("|---|" + "---|"*(len(CATS)+1))
    for t,c,tot,summ in done:
        md.append(f"| {t} | " + " | ".join(str(c[k]) for k in CATS) + f" | {tot} |")
    md.append("")
    rev_rows.append((label,done))

(EV/"summary_report.md").write_text("\n".join(md)+"\n")
(EV/"summary_report.json").write_text(json.dumps({"tasks":TASKS,"models":summary,"per_task":rows,
    "review":{"note":"部分审查；27B 全部 10 任务两遍完成，基础仅 spatial_t1/spatial_t2 两遍完成，其余未审查"},"review_rows":[
        {"model":label,"done":[{"task":t,"counts":c,"total":tot,"process_summary":summ} for t,c,tot,summ in done]} for label,done in rev_rows]},
    ensure_ascii=False,indent=1))
print(json.dumps(summary,ensure_ascii=False,indent=1))
