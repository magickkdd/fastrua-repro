"""Capture calibration images from NON-EVAL LIBERO tasks (never the 10 evaluated ones)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from rua_harness.benches.session import SimServer

OUT = Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/calib/images")
OUT.mkdir(parents=True, exist_ok=True)
# deliberately non-eval suites/tasks (eval set: libero_spatial_t0..t2, libero_object_t0..t2, libero_goal_t0..t1, libero_10_t0..t1)
CASES = [("libero_spatial_swap", 5, 3), ("libero_goal_task", 7, 3), ("libero_object_swap", 4, 3), ("libero_10_swap", 3, 3)]
srv = SimServer("rua_harness.benches.libero.server",
    python="/media/ubuntu/新加卷1/czx-station/Fast-RUA/harness/.venvs/bench-libero/bin/python",
    env_file="/media/ubuntu/新加卷1/czx-station/Fast-RUA/harness/.bench-data/libero-pro/env.sh",
    egl_device="0", log_path=Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/logs/calib_capture.log"), timeout_s=900)
srv.start()
n = 0
meta = []
for suite, idx, k in CASES:
    task = f"{suite}_t{idx}"
    opened = srv.call("open", task=task, seed=0, size=512, profile="libero")
    for step in range(k):
        obs = srv.call("observe", cams=["agentview", "wrist"], robot_mask=False)["obs"]
        for cam in ("agentview", "wrist"):
            n += 1
            p = OUT / f"{n:03d}_{suite}_{cam}.jpg"
            Image.fromarray(np.asarray(obs["images"][cam], dtype=np.uint8)).save(p, quality=95)
            meta.append({"file": p.name, "task": task, "cam": cam, "instruction": opened["facts"]["instruction"]})
        # move a little between captures (random small delta, no task success intent)
        srv.call("goto", pose=[[1,0,0,0.55+0.02*step],[0,1,0,-0.05],[0,0,1,0.20],[0,0,0,1]], ) if False else None
        srv.call("wait", n=5)
    print(task, "captured", k, flush=True)
srv.close()
(OUT.parent / "calib_meta.json").write_text(json.dumps({"source": "non-eval LIBERO tasks", "n_images": n, "items": meta}, ensure_ascii=False, indent=1))
print("TOTAL", n)
