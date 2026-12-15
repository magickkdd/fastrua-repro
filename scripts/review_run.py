#!/usr/bin/env python3
"""Two-pass behavior review via independent gpt-6-luna Responses API sessions.

Pass 1: a fresh session records physical events with timestamps / frame evidence / log evidence.
Pass 2: a brand-new session (no shared state) independently re-verifies every count against frame evidence.
The API key is read from SPACETIME_API_KEY only; never written to disk.
"""
import base64, io, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path
from PIL import Image

WORK = Path("/media/ubuntu/新加卷1/czx-station/work")
REVIEW = WORK / "review"
INPUTS = REVIEW / "inputs"
RAW = REVIEW / "raw"
API = "https://spacetimeai.cc/v1/responses"
MODEL = "gpt-6-luna"
EFFORT = "medium"
CATEGORIES = ["empty_grasp", "drop_or_slip", "placement_or_insertion_failure",
              "free_arm_irrelevant_motion", "unplanned_handover",
              "collision_or_unintended_contact", "other_visible_failure"]

CAT_DESC = """固定事件类别（三个任务完全一致，不得新增或改名类别）:
1. empty_grasp: 夹爪闭合但未抓到目标或抓空。
2. drop_or_slip: 已抓物体在移动、放置过程中掉落或滑脱。
3. placement_or_insertion_failure: 放置、插入或精细对位失败；恢复成功也要计数。
4. free_arm_irrelevant_motion: 非工作臂作无任务必要的移动或观察。
5. unplanned_handover: 不必要或错误的交接，包括隔桌交接、错误时机交接。
6. collision_or_unintended_contact: 机械臂、夹爪或本体碰桌、撞臂或非计划触碰物体。
7. other_visible_failure: 其他明确可见的失败，需写明具体行为。"""

COUNT_RULES = """计数规则:
- 每个独立物理事件计数 1 次；同一事件连续保持不重复计数，恢复后再次发生则另计 1 次。
- 事件必须给出时间戳（秒，视频时间轴）、连续帧范围、证据帧 id、日志依据（如有）和具体行为描述。
- 不要因任务成功就忽略过程事故，也不要因任务失败自行补加未看见的事件。
- 没有明确视频帧证据的事件不得计入总数。"""


def api_call(body, timeout=600, max_retries=8):
    key = os.environ["SPACETIME_API_KEY"]
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    last = None
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(API, data=data, headers={
            "Content-Type": "application/json", "Authorization": "Bearer " + key,
            "User-Agent": "curl/8.5.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            code = e.code
            body_err = e.read()[:500].decode("utf-8", "replace")
            last = f"HTTP {code}: {body_err}"
            print(f"  api attempt {attempt} failed: {last}", flush=True)
            if code in (429, 500, 502, 503, 504, 520, 522, 524):
                time.sleep(min(15 * attempt, 90))
                continue
            raise RuntimeError(last)
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            print(f"  api attempt {attempt} error: {last}", flush=True)
            time.sleep(min(15 * attempt, 90))
    raise RuntimeError("api failed: " + str(last))


def resp_text(d):
    out = []
    for item in d.get("output", []):
        if item.get("type") == "message":
            for c in (item.get("content") or []):
                if c.get("type") == "output_text":
                    out.append(c.get("text", ""))
    return "\n".join(out)


def parse_json(text):
    i = text.find("{")
    j = text.rfind("}")
    if i < 0 or j <= i:
        raise ValueError("no JSON object in output: " + text[:300])
    return json.loads(text[i:j + 1])


def encode_frame(path, w=960, h=540, quality=80):
    im = Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality)
    return base64.b64encode(buf.getvalue()).decode()


def build_material(meta, include_images=True, max_frames=None):
    """Text description + optional interleaved images (list of content parts)."""
    lines = []
    lines.append(f"任务: {meta['task']}  seed={meta['seed']}  profile={meta['profile']}")
    lines.append(f"指令: {meta['instruction']}")
    lines.append(f"控制步上限 step_limit: {meta['step_limit']}")
    lines.append(f"成功判据: {meta['success_criterion']}")
    orr = meta["objective_result"]
    lines.append("客观运行字段: " + json.dumps(orr, ensure_ascii=False))
    lines.append("")
    lines.append("完整动作/决策日志 — cells.jsonl（每个 Python 工具单元: code/output/error/step_before->step_after/turn）:")
    for c in meta["cells_log"]:
        lines.append(json.dumps({k: c.get(k) for k in ("cell", "turn", "code", "output", "error",
                                                       "seconds", "step_before", "step_after")},
                                ensure_ascii=False))
    lines.append("")
    lines.append("完整对话回复日志 replies_log（turn/calls/text/finish_reason/usage/seconds）:")
    for r in meta["replies_log"]:
        lines.append(json.dumps(r, ensure_ascii=False))
    lines.append("")
    lines.append("视频时间轴说明: 视频 [0, 3.5)s 为标题卡；随后每个 Python 单元一个幻灯片（每段 2.4 s，按 cell 顺序，"
                 "依次为 cell 1..N）；最后 4.5 s 为结果卡。幻灯片内画面静止，显示该单元执行后的仿真视角"
                 "（agentview 左上、wrist 左下）与该轮的模型回复/Python 代码/执行输出。")
    lines.append(f"已按时间戳抽取视频帧（固定间隔每 5 s + 每个动作前后关键帧），共 {len(meta['frames_manifest'])} 帧：")
    for f in meta["frames_manifest"]:
        lines.append(f"[{f['id']}] t={f['t']:.1f}s roles={','.join(f['roles'])} file={f['file']}")
    text = "\n".join(lines)
    if not include_images:
        return [{"type": "input_text", "text": text}]
    parts = [{"type": "input_text", "text": text}]
    manifest = meta["frames_manifest"]
    for f in manifest:
        parts.append({"type": "input_text", "text": f"帧 [{f['id']}] t={f['t']:.1f}s roles={','.join(f['roles'])}"})
        parts.append({"type": "input_image", "image_url": "data:image/jpeg;base64," + encode_frame(WORK / "review" / f["file"])})
    return parts


def pass1(meta):
    sys_prompt = (
        "你是一个独立的机器人操作行为审查员。你只看到原始视频抽帧、完整动作/决策日志、任务定义和成功判据；"
        "你不需要相信任何执行方结论，只根据帧证据与日志独立判断。\n\n"
        + CAT_DESC + "\n\n" + COUNT_RULES + "\n\n"
        "这是第一遍审查：逐事件记录。请输出严格 JSON（不要 markdown 代码块外的文字）：\n"
        "{\n"
        ' "video": "<task>",\n'
        ' "events": [ {"category": "<7类之一>", "timestamp_start_s": <number>, "timestamp_end_s": <number>, '
        '"frame_range": "<起始帧id..结束帧id>", "evidence_frame_ids": ["F03", ...], '
        '"log_evidence": "<日志依据或空字符串>", "description": "<具体可见行为一句话>"} ],\n'
        ' "process_summary": "<一句话过程总结>"\n'
        "}\n"
        "注意: 没有证据不要编造事件；events 可为空数组。每个独立物理事件一条。"
    )
    content = build_material(meta)
    body = {"model": MODEL, "reasoning": {"effort": EFFORT}, "instructions": sys_prompt,
            "input": [{"role": "user", "content": content}], "max_output_tokens": 6000}
    d = api_call(body)
    txt = resp_text(d)
    (RAW / f"{meta['task']}_pass1_raw.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    (RAW / f"{meta['task']}_pass1_text.txt").write_text(txt)
    return parse_json(txt), d.get("usage")


def pass2(meta, p1):
    sys_prompt = (
        "你是一个独立的机器人操作行为审查员，这是第二遍复核（全新会话，不继承任何先前上下文）。"
        "下面给出与第一遍相同的原始材料（任务定义、完整动作/决策日志、按时间戳抽取的视频帧）以及第一遍的候选事件列表。"
        "请用视频帧证据独立复核所有计数：\n"
        "- 对每个候选事件：必须在帧中找到对应证据才保留（写出 evidence_frame_ids）；"
        "找不到对应视频帧证据的删除；证据不足的放入 uncertain 且不计入总数。\n"
        "- 检查是否把同一连续物理事件重复计数（连续保持不重复；恢复后再次发生另计 1 次）；检查是否遗漏明显有证据的事件。\n"
        "- 只保留有证据的下界；不因任务成功忽略事故，也不因失败补加未看见的事件。\n\n"
        + CAT_DESC + "\n\n" + COUNT_RULES + "\n\n"
        "只输出严格 JSON:\n"
        "{\n"
        ' "video": "<task>",\n'
        ' "verified_events": [ {"category": "...", "timestamp_start_s": <number>, "timestamp_end_s": <number>, '
        '"frame_range": "...", "evidence_frame_ids": ["F03",...], "log_evidence": "...", "description": "..."} ],\n'
        ' "deleted_candidates": [ {"candidate_description": "...", "reason": "..."} ],\n'
        ' "uncertain": [ {"candidate_description": "...", "reason": "..."} ],\n'
        ' "counts": {"empty_grasp": 0, "drop_or_slip": 0, "placement_or_insertion_failure": 0, '
        '"free_arm_irrelevant_motion": 0, "unplanned_handover": 0, "collision_or_unintended_contact": 0, '
        '"other_visible_failure": 0},\n'
        ' "total": <verified_events 数量>,\n'
        ' "process_summary": "<一句话过程总结>"\n'
        "}"
    )
    content = build_material(meta)
    head = ("第一遍候选事件（仅作为待复核候选，不是结论）:\n"
            + json.dumps({"events": p1.get("events", []), "process_summary": p1.get("process_summary", "")},
                         ensure_ascii=False))
    content = [{"type": "input_text", "text": head}] + content
    body = {"model": MODEL, "reasoning": {"effort": EFFORT}, "instructions": sys_prompt,
            "input": [{"role": "user", "content": content}], "max_output_tokens": 6000}
    d = api_call(body)
    txt = resp_text(d)
    (RAW / f"{meta['task']}_pass2_raw.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    (RAW / f"{meta['task']}_pass2_text.txt").write_text(txt)
    return parse_json(txt), d.get("usage")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    tasks = sys.argv[1:] or ["libero_spatial_t0", "libero_object_t0", "libero_goal_t0"]
    for task in tasks:
        meta = json.loads((INPUTS / f"{task}_review_input.json").read_text())
        print("PASS1", task, flush=True)
        p1, u1 = pass1(meta)
        (RAW / f"{task}_pass1.json").write_text(json.dumps(p1, ensure_ascii=False, indent=1))
        print("  pass1 events:", len(p1.get("events", [])), "usage:", (u1 or {}).get("total_tokens"), flush=True)
        print("PASS2", task, flush=True)
        p2, u2 = pass2(meta, p1)
        (RAW / f"{task}_pass2.json").write_text(json.dumps(p2, ensure_ascii=False, indent=1))
        print("  pass2 verified:", len(p2.get("verified_events", [])), "total:", p2.get("total"),
              "usage:", (u2 or {}).get("total_tokens"), flush=True)


if __name__ == "__main__":
    main()
