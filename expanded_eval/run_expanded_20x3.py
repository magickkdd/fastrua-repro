#!/usr/bin/env python3
"""20 LIBERO tasks x seeds 0/1/2 for the final P1D version (p1d on) and the baseline (p1d off)."""
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = Path(__file__).resolve().parent
OUT_ROOT = Path("/media/ubuntu/新加卷1/czx-data/fastrua-p1d/20261219T004757+0800/runs/expanded_eval")
POLICY_PYTHON = "/media/ubuntu/新加卷1/czx-station/work/envs/policy/bin/python"
LIBERO_PYTHON = str(ROOT / "harness/.venvs/bench-libero/bin/python")
API_BASE = "http://127.0.0.1:8080/v1"
MODEL = "Qwen4-35B-A3B"
SAM3_URL = "http://127.0.0.1:18300"
INFRA_ENDS = {"gateway_error", "infrastructure_error", "service_error", "simulator_error"}
SUITE_LIMITS = {"libero_spatial": 220, "libero_object": 280, "libero_goal": 300, "libero_10": 520}
EXCLUDED_SUITES = ("libero_10",)
TASKS = [f"{suite}_t{index}" for suite in SUITE_LIMITS
         if suite not in EXCLUDED_SUITES for index in range(5)]
SEEDS = (0, 1, 2)


def now():
    return datetime.datetime.now().astimezone().isoformat()


def run_arm(arm, p1d):
    out_root = OUT_ROOT / arm
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = out_root / "summary.json"
    rows = json.loads(summary_path.read_text()) if summary_path.exists() else []
    done = {(row.get("task"), row.get("seed")) for row in rows if row.get("valid")}
    for task in TASKS:
        suite = task.rsplit("_t", 1)[0]
        limit = SUITE_LIMITS[suite]
        for seed in SEEDS:
            if (task, seed) in done:
                print(f"SKIP {arm} {task} seed {seed}: already valid", flush=True)
                continue
            outdir = out_root / f"{task}_s{seed}" / "attempt-01"
            outdir.mkdir(parents=True, exist_ok=True)
            flags = ["--set", "text_max_chars=40000", "--set", "text_low_chars=28000",
                     "--set", "keep_recent_turns=6"]
            flags += ["--set", "p1d=true"] if p1d else ["--set", "p1d=false"]
            command = (f"cd {ROOT} && API_BASE={API_BASE} MODEL={MODEL} SAM3_URL={SAM3_URL} "
                       f"RUA_HARNESS_PYTHON={POLICY_PYTHON} RUA_HARNESS_LIBERO_PYTHON={LIBERO_PYTHON} "
                       f"OUT_DIR={outdir} TASK={task} SEED={seed} DEPTH=true MAX_TURNS=60 BUDGET_S=1800 "
                       "IMAGES_MAX=6 IMAGES_LOW=4 bash examples/eval/eval_libero.sh " + " ".join(flags))
            env = os.environ.copy()
            for name in ("GH_TOKEN", "HF_TOKEN", "SPACETIME_API_KEY"):
                env.pop(name, None)
            env.update({"API_BASE": API_BASE, "MODEL": MODEL, "SAM3_URL": SAM3_URL,
                        "RUA_HARNESS_PYTHON": POLICY_PYTHON, "RUA_HARNESS_LIBERO_PYTHON": LIBERO_PYTHON,
                        "OUT_DIR": str(outdir), "TASK": task, "SEED": str(seed), "DEPTH": "true",
                        "MAX_TURNS": "60", "BUDGET_S": "1800", "IMAGES_MAX": "6", "IMAGES_LOW": "4"})
            row = {"arm": arm, "p1d": p1d, "task": task, "seed": seed, "step_limit": limit, "started_at": now(),
                   "output_dir": str(outdir), "command": command}
            with (WORK / "commands.log").open("a", encoding="utf-8") as handle:
                handle.write(f"\n# expanded {arm}: {task} seed {seed}\n{command}\n")
            print(f"START {arm} {task} seed {seed}", flush=True)
            with (outdir / "launcher.log").open("w", encoding="utf-8") as log:
                completed = subprocess.run(["bash", "examples/eval/eval_libero.sh", *flags], cwd=ROOT,
                                           env=env, stdout=log, stderr=subprocess.STDOUT, check=False)
            paths = sorted(outdir.rglob("result.json"), key=lambda p: p.stat().st_mtime)
            result = json.loads(paths[-1].read_text()) if paths else None
            end = result.get("end") if result else None
            row.update({"runner_exit_code": completed.returncode, "completed_at": now(),
                        "result_json": str(paths[-1]) if paths else None,
                        "record": str(paths[-1].parent) if paths else None,
                        "valid": bool(result and result.get("task") == task and int(result.get("seed", -1)) == seed
                                      and end not in INFRA_ENDS and completed.returncode == 0),
                        "success": bool(result.get("success")) if result else None,
                        "end": end, "step": result.get("step") if result else None,
                        "turns": result.get("turns") if result else None,
                        "seconds": result.get("seconds") if result else None,
                        "tokens": result.get("tokens") if result else None,
                        "init_state": result.get("init_state") if result else None,
                        "instruction": result.get("instruction") if result else None})
            rows = [r for r in rows if not (r["task"] == task and r["seed"] == seed)] + [row]
            rows.sort(key=lambda r: (TASKS.index(r["task"]), r["seed"]))
            tmp = summary_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, summary_path)
            print("DONE {} {} seed {} valid={} success={} end={} steps={}/{} turns={}".format(arm, task, seed, row.get("valid"), row.get("success"), row.get("end"), row.get("step"), limit, row.get("turns")), flush=True)


if __name__ == "__main__":
    arm = sys.argv[1]
    run_arm(arm, p1d=(arm == "final"))
