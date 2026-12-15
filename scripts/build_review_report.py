#!/usr/bin/env python3
import hashlib, json
from pathlib import Path

WORK = Path("/media/ubuntu/新加卷1/czx-station/work")
REVIEW = WORK / "review"
RAW = REVIEW / "raw"
INPUTS = REVIEW / "inputs"
EVAL = WORK / "eval_libero"
CATS = ["empty_grasp", "drop_or_slip", "placement_or_insertion_failure",
        "free_arm_irrelevant_motion", "unplanned_handover",
        "collision_or_unintended_contact", "other_visible_failure"]
TASKS = ["libero_spatial_t0", "libero_object_t0", "libero_goal_t0"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    report = {
        "meta": {
            "reviewer_model": "gpt-6-luna",
            "provider": "spacetime",
            "base_url": "https://spacetimeai.cc/v1",
            "wire_api": "responses",
            "reasoning_effort": "medium",
            "protocol": "two passes, each in a fresh stateless Responses API session (no previous_response_id, no main-agent context)",
            "inputs": ["full task video (mp4)", "timestamped video frames: fixed interval every 5s + before/after each action cell",
                       "full action/decision log (cells.jsonl code/output/error/step; replies_log)", "task definition + success criterion"],
            "not_provided": ["main execution agent self-summary", "finish summary / conclusions"],
            "event_categories": CATS,
            "counting_rules": "each independent physical event counts 1; continuous persistence not recounted; recurrence after recovery counts 1 again; only frame-evidenced events count; uncertain excluded from total",
        },
        "videos": {},
        "totals": {**{c: 0 for c in CATS}, "total": 0},
    }
    for task in TASKS:
        meta = json.loads((INPUTS / f"{task}_review_input.json").read_text())
        p2 = json.loads((RAW / f"{task}_pass2.json").read_text())
        p1 = json.loads((RAW / f"{task}_pass1.json").read_text())
        fmap = {f["id"]: f for f in meta["frames_manifest"]}
        rec = next(EVAL.glob(f"{task}_s0-*"))
        video = rec / "video.mp4"
        events = []
        counts = {c: 0 for c in CATS}
        for e in p2.get("verified_events", []):
            ev = dict(e)
            ev["evidence_frames"] = [fmap[i]["file"] if i in fmap else i for i in e.get("evidence_frame_ids", [])]
            ev["evidence_frames_resolved"] = [
                {"id": i, "t": fmap[i]["t"], "file": fmap[i]["file"], "roles": fmap[i]["roles"]}
                for i in e.get("evidence_frame_ids", []) if i in fmap
            ]
            events.append(ev)
            if ev.get("category") in counts:
                counts[ev["category"]] += 1
        total = len(events)
        report["videos"][task] = {
            "video": str(video.relative_to(WORK)),
            "video_sha256": sha256(video),
            "record_dir": str(rec.relative_to(WORK)),
            "instruction": meta["instruction"],
            "seed": meta["seed"],
            "success": meta["objective_result"]["success"],
            "step": meta["objective_result"]["step"],
            "step_limit": meta["objective_result"]["step_limit"],
            "turns": meta["objective_result"]["turns"],
            "process_summary": p2.get("process_summary", ""),
            "counts": counts,
            "total": total,
            "events": events,
            "deleted_candidates": p2.get("deleted_candidates", []),
            "uncertain": p2.get("uncertain", []),
            "pass1_event_count": len(p1.get("events", [])),
        }
        for c in CATS:
            report["totals"][c] += counts[c]
        report["totals"]["total"] += total
    (REVIEW / "behavior_review.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))

    # markdown
    L = []
    L.append("# Behavior Review — 基础 Qwen4-35B-A3B + Fast-RUA Harness (LIBERO, 3 tasks, seed 0)\n")
    L.append("独立会话复评（gpt-6-luna，provider=spacetime，wire_api=responses，reasoning_effort=medium）。"
             "两遍均为全新无状态会话（不继承主执行 Agent 上下文；未提供主 Agent 自我总结或 finish 结论）。"
             "第一遍逐事件记录，第二遍全新会话按视频帧证据独立复核计数；无帧证据的事件已删除，"
             "证据不足者列入 uncertain 且不计入总数。\n")
    L.append("输入：每个任务的完整视频、按时间戳抽取的帧序列（每 5 s 固定间隔 + 每个动作前/后关键帧）、"
             "完整动作/决策日志（Python 单元代码/输出/步数、模型回复与耗时）以及任务定义与成功判据。\n")
    L.append("## 每任务事件计数\n")
    short = ["empty_grasp", "drop_or_slip", "placement/insertion_failure", "free_arm_irrelevant_motion",
             "unplanned_handover", "collision/unintended_contact", "other_visible_failure", "总事件数"]
    L.append("| 任务(video) | " + " | ".join(short) + " |")
    L.append("|---|" + "---|" * len(short))
    for task in TASKS:
        v = report["videos"][task]
        row = [str(v["counts"][c]) for c in CATS] + [str(v["total"])]
        L.append(f"| {task} | " + " | ".join(row) + " |")
    t = report["totals"]
    L.append("| **合计（3 条视频）** | " + " | ".join([str(t[c]) for c in CATS] + [str(t["total"])]) + " |")
    L.append("")
    L.append("> 仅统计这 3 条实际录制视频中可见且有帧证据的事件，不外推到完整评测集。\n")
    L.append("## 逐视频事件与证据\n")
    for task in TASKS:
        v = report["videos"][task]
        L.append(f"### {task}\n")
        L.append(f"- 视频: `{v['video']}` (sha256 `{v['video_sha256'][:16]}…`)")
        L.append(f"- 指令: {v['instruction']}")
        L.append(f"- 运行结果: success={v['success']} · step {v['step']}/{v['step_limit']} · turns {v['turns']}")
        L.append(f"- 过程总结: {v['process_summary']}")
        L.append(f"- 计数: " + ", ".join(f"`{c}`={v['counts'][c]}" for c in CATS if v['counts'][c]) + (f" · total={v['total']}" if v['total'] else " · total=0"))
        L.append("")
        if v["events"]:
            L.append("| # | 时间(s) | 类别 | 帧范围 | 证据帧路径 | 描述 | 日志依据 |")
            L.append("|---|---|---|---|---|---|---|")
            for i, e in enumerate(v["events"], 1):
                frames = "<br>".join(f"`{f}`" for f in e.get("evidence_frames", []))
                desc = str(e.get("description", "")).replace("|", "/")
                log = str(e.get("log_evidence", "")).replace("|", "/")
                L.append(f"| {i} | {e.get('timestamp_start_s')}–{e.get('timestamp_end_s')} | `{e.get('category')}` | "
                         f"{e.get('frame_range')} | {frames} | {desc} | {log} |")
            L.append("")
        if v["uncertain"]:
            L.append("uncertain (不计入): " + json.dumps(v["uncertain"], ensure_ascii=False))
            L.append("")
        if v["deleted_candidates"]:
            L.append("deleted (无证据): " + json.dumps(v["deleted_candidates"], ensure_ascii=False))
            L.append("")
    (REVIEW / "behavior_review.md").write_text("\n".join(L) + "\n")
    print("WROTE", REVIEW / "behavior_review.json", REVIEW / "behavior_review.md")
    print("totals:", json.dumps(report["totals"], ensure_ascii=False))


if __name__ == "__main__":
    main()
