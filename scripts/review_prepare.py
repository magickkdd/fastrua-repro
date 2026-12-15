#!/usr/bin/env python3
"""Extract timestamped review frames from each task video + build objective review inputs."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image

WORK = Path("/media/ubuntu/新加卷1/czx-station/work")
EVAL = WORK / "eval_libero"
REVIEW = WORK / "review"
FRAMES_ROOT = REVIEW / "frames"
INPUTS = REVIEW / "inputs"
INTRO, CELL, OUTRO = 3.5, 2.4, 4.5
FIXED_EVERY = 5.0


def run_ffmpeg(video, t, out, scale=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
           "-q:v", "2", str(out)]
    if scale:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
               "-vf", f"scale={scale[0]}:{scale[1]}", "-q:v", "3", str(out)]
    subprocess.run(cmd, check=True)


def main():
    REVIEW.mkdir(parents=True, exist_ok=True)
    INPUTS.mkdir(parents=True, exist_ok=True)
    recs = sorted(EVAL.glob("libero_*_s0-*"))
    for rec in recs:
        res = json.loads((rec / "result.json").read_text())
        task = res["task"]
        cells = [json.loads(l) for l in (rec / "cells.jsonl").read_text().splitlines() if l.strip()]
        n = len(cells)
        video = rec / "video.mp4"
        dur = INTRO + n * CELL + OUTRO
        # --- timestamps: fixed interval + before/after each cell action ---
        tmap = {}
        def add(t, role):
            k = round(t, 1)
            tmap.setdefault(k, [])
            if role not in tmap[k]:
                tmap[k].append(role)
        t = 2.5
        while t < dur - 0.3:
            add(t, "fixed")
            t += FIXED_EVERY
        for c in cells:
            i = c["cell"]
            ts = INTRO + (i - 1) * CELL
            te = INTRO + i * CELL
            add(ts + 0.2, f"cell{i:02d}_before")
            add(te - 0.2, f"cell{i:02d}_after")
        ts_sorted = sorted(tmap)
        outdir = FRAMES_ROOT / task
        outdir.mkdir(parents=True, exist_ok=True)
        manifest = []
        for idx, ts in enumerate(ts_sorted):
            fname = f"{idx:03d}_t{ts:05.1f}.jpg"
            out = outdir / fname
            # evidence frame: extract at source resolution via ffmpeg (qscale 2 -> near-lossless)
            run_ffmpeg(video, ts, out)
            manifest.append({"id": f"F{idx:02d}", "file": f"frames/{task}/{fname}", "t": ts,
                             "roles": tmap[ts]})
        # --- dialogue replies (objective) ---
        replies = []
        for l in (rec / "events.jsonl").read_text().splitlines():
            if not l.strip():
                continue
            e = json.loads(l)
            if e.get("kind") == "reply":
                replies.append({"turn": e.get("turn"), "calls": e.get("calls"), "finish_reason": e.get("finish_reason"),
                                "text": e.get("text"), "seconds": e.get("seconds"), "usage": e.get("usage")})
        meta = {
            "task": task, "seed": res.get("seed"), "profile": "libero",
            "instruction": res.get("instruction"),
            "step_limit": res.get("step_limit"),
            "success_criterion": ("LIBERO episode ends in success at the first control step where env.check_success() holds "
                                  "(task goal predicates satisfied). Otherwise the episode ends when the control-step budget "
                                  "(step_limit) is spent, the model calls finish, or reply/time budget runs out; "
                                  "success=false in that case."),
            "objective_result": {k: res.get(k) for k in ("success", "step", "step_limit", "end", "turns", "cells",
                                                          "tokens", "pictures", "seconds", "robot_calls", "errors")},
            "verdict": res.get("verdict"),
            "cells_log": cells,
            "replies_log": replies,
            "frames_manifest": manifest,
        }
        outp = INPUTS / f"{task}_review_input.json"
        outp.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        print(json.dumps({"task": task, "video": str(video), "duration_s": dur, "n_frames": len(manifest),
                          "n_cells": n, "input": str(outp)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
