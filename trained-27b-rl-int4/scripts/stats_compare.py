#!/usr/bin/env python3
"""Aggregate per-episode metrics for base Qwen4 vs Fast-RUA-27B-RL 4-bit over 10 LIBERO tasks."""
import json, math, statistics
from pathlib import Path

W = Path("/media/ubuntu/新加卷1/czx-station/work")
D = Path("/media/ubuntu/新加卷1/czx-data/fastrua-27b-rl-int4")
BASE_OLD = W / "eval_libero"                 # original 3 runs
BASE_NEW = D / "results/expanded_eval/base_qwen4"
TR = D / "results/expanded_eval/trained_27b_rl_int4"
TASKS = ["libero_spatial_t0","libero_spatial_t1","libero_spatial_t2",
         "libero_object_t0","libero_object_t1","libero_object_t2",
         "libero_goal_t0","libero_goal_t1","libero_10_t0","libero_10_t1"]


def p95(v):
    s = sorted(v); k = max(1, math.ceil(0.95*len(s))); return s[k-1]


def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k/n; den = 1+z*z/n
    c = (p + z*z/(2*n))/den
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return (max(0.0, c-h), min(1.0, c+h))


def find_rec(root: Path, task: str):
    hits = sorted(root.glob(f"{task}_s0-*"))
    # prefer the most recent complete record (has result.json)
    for h in reversed(hits):
        if (h/"result.json").exists(): return h
    return None


def episode(rec: Path):
    r = json.loads((rec/"result.json").read_text())
    ev = [json.loads(l) for l in (rec/"events.jsonl").read_text().splitlines() if l.strip()]
    reps = [e for e in ev if e.get("kind")=="reply"]
    lat = [e["seconds"] for e in reps]
    tok = {"prompt":0,"completion":0,"cached":0}
    for e in reps:
        u = e.get("usage") or {}
        for k in tok: tok[k] += int(u.get(k,0) or 0)
    # simulator/robot time from tool_call_timing events
    tool_t = [e.get("s",0.0) for e in ev if e.get("kind")=="tool_call_timing"]
    robot = r.get("robot_calls") or {}
    return {"task": r["task"], "success": bool(r["success"]), "step": r.get("step"),
            "step_limit": r.get("step_limit"), "turns": r.get("turns"), "end": r.get("end"),
            "wall_s": r.get("seconds"), "open_s": r.get("open_s"),
            "lat_median": round(statistics.median(lat),3) if lat else None,
            "lat_p95": round(p95(lat),3) if lat else None,
            "tokens": tok, "robot_calls": robot,
            "tool_time_s": round(sum(tool_t),2),
            "errors": r.get("errors") or []}


def collect(root: Path, tasks):
    out = {}
    for t in tasks:
        rec = find_rec(root, t)
        out[t] = episode(rec) if rec else None
    return out


def summarize(name, eps):
    vals = [e for e in eps.values() if e]
    n = len(vals); k = sum(1 for e in vals if e["success"])
    lo, hi = wilson(k, n)
    walls = [e["wall_s"] for e in vals if e["wall_s"] is not None]
    lat = [e["lat_median"] for e in vals if e["lat_median"] is not None]
    lats = [e["lat_p95"] for e in vals if e["lat_p95"] is not None]
    tok = {kk: sum(e["tokens"][kk] for e in vals) for kk in ("prompt","completion","cached")}
    return {"model": name, "n": n, "success": k, "success_rate": round(k/n,4) if n else None,
            "ci95": [round(lo,4), round(hi,4)],
            "wall_s": {"min": min(walls) if walls else None, "median": round(statistics.median(walls),1) if walls else None, "max": max(walls) if walls else None},
            "lat_median_of_tasks": round(statistics.median(lat),3) if lat else None,
            "lat_p95_of_tasks": round(p95(lats),3) if lats else None,
            "tokens": tok, "episodes": eps}


base = {**collect(BASE_OLD, ["libero_spatial_t0","libero_object_t0","libero_goal_t0"]),
        **collect(BASE_NEW, [t for t in TASKS if t not in ("libero_spatial_t0","libero_object_t0","libero_goal_t0")])}
tr = collect(TR, TASKS)
out = {"tasks": TASKS,
       "base_qwen4": summarize("Qwen4-35B-A3B (base, llama-server)", base),
       "trained_27b_rl_int4": summarize("Fast-RUA-27B-RL W4A16 GPTQ (vLLM)", tr)}
(D/"results/expanded_eval/comparison.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

md = ["# Expanded eval: base Qwen4 vs Fast-RUA-27B-RL 4-bit (10 LIBERO tasks, seed 0)\n",
      "| model | success | 95% CI | wall s min/median/max | per-turn latency median (task median) | p95 of task p95 | cached tokens |",
      "|---|---|---|---|---|---|---|"]
for key in ("base_qwen4","trained_27b_rl_int4"):
    s = out[key]
    md.append(f"| {s['model']} | {s['success']}/{s['n']} ({s['success_rate']}) | [{s['ci95'][0]}, {s['ci95'][1]}] | "
              f"{s['wall_s']['min']}/{s['wall_s']['median']}/{s['wall_s']['max']} | {s['lat_median_of_tasks']} | {s['lat_p95_of_tasks']} | {s['tokens']['cached']} |")
md.append("\n| task | base success | base steps | base turns | base end | 27B success | 27B steps | 27B turns | 27B end |")
md.append("|---|---|---|---|---|---|---|---|---|")
for t in TASKS:
    b = base.get(t); r = tr.get(t)
    def f(e, k, d="-"):
        return str(e[k]) if e and e.get(k) is not None else d
    md.append(f"| {t} | {f(b,'success')} | {f(b,'step')}/{f(b,'step_limit')} | {f(b,'turns')} | {f(b,'end')} | "
              f"{f(r,'success')} | {f(r,'step')}/{f(r,'step_limit')} | {f(r,'turns')} | {f(r,'end')} |")
(D/"results/expanded_eval/comparison.md").write_text("\n".join(md)+"\n")
print(json.dumps({k: {kk: v[kk] for kk in ("n","success","success_rate","ci95","wall_s","lat_median_of_tasks","lat_p95_of_tasks")} for k,v in out.items() if k!="tasks"}, ensure_ascii=False, indent=1))
