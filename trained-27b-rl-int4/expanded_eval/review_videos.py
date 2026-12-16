#!/usr/bin/env python3
"""Two-pass behavior review (gpt-6-luna, independent sessions) for a set of LIBERO records.

usage: review_videos.py <records_root> <out_root> <task...>
"""
import base64, io, json, os, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
from PIL import Image

CATS = ["empty_grasp","drop_or_slip","placement_or_insertion_failure",
        "free_arm_irrelevant_motion","unplanned_handover",
        "collision_or_unintended_contact","other_visible_failure"]
CAT_DESC = """固定事件类别:
1. empty_grasp: 夹爪闭合但未抓到目标或抓空。
2. drop_or_slip: 已抓物体在移动、放置过程中掉落或滑脱。
3. placement_or_insertion_failure: 放置、插入或精细对位失败；恢复成功也要计数。
4. free_arm_irrelevant_motion: 非工作臂作无任务必要的移动或观察。
5. unplanned_handover: 不必要或错误的交接，包括隔桌交接、错误时机交接。
6. collision_or_unintended_contact: 机械臂、夹爪或本体碰桌、撞臂或非计划触碰物体。
7. other_visible_failure: 其他明确可见的失败，需写明具体行为。"""
RULES = """计数规则:
- 每个独立物理事件计数 1 次；同一事件连续保持不重复计数，恢复后再次发生则另计 1 次。
- 事件必须给出时间戳（秒）、连续帧范围、证据帧 id、日志依据（如有）和具体行为描述。
- 只保留有帧证据的事件；无证据删除，证据不足放 uncertain 且不计入总数。"""
API = "https://spacetimeai.cc/v1/responses"
MODEL = "gpt-6-luna"
INTRO, CELL, OUTRO = 3.5, 2.4, 4.5


def api(body, timeout=900, tries=12):
    key = os.environ["SPACETIME_API_KEY"]
    data = json.dumps(body, ensure_ascii=False).encode()
    for i in range(1, tries+1):
        time.sleep(8)
        try:
            req = urllib.request.Request(API, data=data, headers={"Content-Type":"application/json",
                "Authorization":"Bearer "+key, "User-Agent":"curl/8.5.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"[api] try {i}/{tries} HTTP {e.code}: {e.read()[:300]!r}", file=sys.stderr, flush=True)
            if e.code in (403,429,500,502,503,504,520,522,524):
                time.sleep(min(20*i, 120)); continue
            raise
        except Exception as e:
            print(f"[api] try {i}/{tries} {type(e).__name__}: {e}", file=sys.stderr, flush=True)
            time.sleep(min(20*i, 120))
    raise RuntimeError("api failed")


def resp_text(d):
    out=[]
    for it in d.get("output",[]):
        if it.get("type")=="message":
            for c in (it.get("content") or []):
                if c.get("type")=="output_text": out.append(c.get("text",""))
    return "\n".join(out)


def parse_json(t):
    i=t.find("{"); j=t.rfind("}")
    return json.loads(t[i:j+1])


def extract(video, t, out):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{t:.2f}","-i",str(video),"-frames:v","1",str(out)], check=True)


def encode(p, w=480, h=270, q=45):
    im = Image.open(p).convert("RGB").resize((w,h), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format="JPEG", quality=q)
    return base64.b64encode(buf.getvalue()).decode()


def prepare(rec: Path, outdir: Path):
    res = json.loads((rec/"result.json").read_text())
    cells = [json.loads(l) for l in (rec/"cells.jsonl").read_text().splitlines() if l.strip()]
    n = len(cells); video = rec/"video.mp4"; dur = INTRO + n*CELL + OUTRO
    outdir.mkdir(parents=True, exist_ok=True)
    ts = {}
    def add(t, role):
        k = round(t,1); ts.setdefault(k, [])
        if role not in ts[k]: ts[k].append(role)
    t = 4.0
    while t < dur-0.5:
        add(t, "fixed"); t += 8.0
    for c in cells:
        i=c["cell"]; add(INTRO+(i-1)*CELL+0.2, f"cell{i:02d}_before"); add(INTRO+i*CELL-0.2, f"cell{i:02d}_after")
    man=[]
    for idx, tt in enumerate(sorted(ts)):
        f = outdir/f"{idx:03d}_t{tt:05.1f}.jpg"
        extract(video, tt, f)
        man.append({"id":f"F{idx:02d}","file":str(f),"t":tt,"roles":ts[tt]})
    # cap frames: keep all after-frames of motion cells + fixed every ~16s to <= 22 frames
    keep = [m for m in man if any(r.endswith("_after") for r in m["roles"])]
    if len(keep) > 22:
        keep = keep[-22:]
    else:
        extra = [m for m in man if m not in keep][::2]
        keep = keep + extra[:22-len(keep)]
    keep = sorted(keep, key=lambda m: m["t"])
    if len(keep) > 8:
        # keep first, last, and 6 evenly-spread frames
        idx = sorted(set([0,1,2,3,len(keep)//2,len(keep)-4,len(keep)-3,len(keep)-2,len(keep)-1]))
        idx = [i for i in idx if 0 <= i < len(keep)][:8]
        keep = [keep[i] for i in idx]
    keep = sorted(keep, key=lambda m: m["t"])
    for i,m in enumerate(keep): m["id"]=f"F{i:02d}"
    reps=[json.loads(l) for l in (rec/"events.jsonl").read_text().splitlines() if '"kind": "reply"' in l]
    return {"task": res["task"], "seed": res["seed"], "instruction": res.get("instruction"),
            "step_limit": res.get("step_limit"),
            "objective": {k: res.get(k) for k in ("success","step","step_limit","end","turns","tokens","seconds")},
            "cells": [{k:c.get(k) for k in ("cell","turn","code","output","error","step_before","step_after")} for c in cells],
            "replies": [{k:e.get(k) for k in ("turn","calls","finish_reason","text","seconds","usage")} for e in reps],
            "frames": keep, "video": str(video)}


def material(meta, with_images=True):
    L=[]
    L.append(f"任务: {meta['task']} seed={meta['seed']}")
    L.append(f"指令: {meta.get('instruction')}")
    L.append(f"成功判据: LIBERO env.check_success() 首次为真即成功；步数预算 {meta.get('step_limit')}。")
    L.append("客观运行字段: "+json.dumps(meta["objective"], ensure_ascii=False))
    L.append("完整动作/决策日志:")
    for c in meta["cells"]:
        c2 = dict(c)
        for k in ("code","output","error"):
            if isinstance(c2.get(k), str) and len(c2[k])>700: c2[k]=c2[k][:700]+"...[trunc]"
        L.append(json.dumps(c2, ensure_ascii=False))
    L.append("回复日志:")
    for r in meta["replies"]:
        r2 = dict(r)
        if isinstance(r2.get("text"), str) and len(r2["text"])>600: r2["text"]=r2["text"][:600]+"...[trunc]"
        L.append(json.dumps(r2, ensure_ascii=False))
    L.append(f"视频说明: 0-3.5s 标题卡；随后每个 Python 单元 2.4s；最后 4.5s 结果卡。共 {len(meta['frames'])} 帧：")
    for f in meta["frames"]: L.append(f"[{f['id']}] t={f['t']:.1f}s roles={','.join(f['roles'])}")
    parts=[{"type":"input_text","text":"\n".join(L)}]
    if with_images:
        for f in meta["frames"]:
            parts.append({"type":"input_text","text":f"帧 [{f['id']}] t={f['t']:.1f}s"})
            parts.append({"type":"input_image","image_url":"data:image/jpeg;base64,"+encode(f["file"])})
    return parts


def pass1(meta):
    sp = ("你是独立的机器人操作行为审查员，只依据视频帧、完整动作/决策日志、任务定义与成功判据判断，不信任何执行方结论。\n\n"
          + CAT_DESC + "\n\n" + RULES + "\n\n第一遍逐事件记录，输出严格 JSON:\n"
          '{"video":"<task>","events":[{"category":"<7类之一>","timestamp_start_s":0,"timestamp_end_s":0,'
          '"frame_range":"F00..F01","evidence_frame_ids":["F00"],"log_evidence":"","description":""}],'
          '"process_summary":""}')
    body={"model":MODEL,"reasoning":{"effort":"medium"},"instructions":sp,
          "input":[{"role":"user","content":material(meta)}],"max_output_tokens":4000}
    d=api(body); return parse_json(resp_text(d)), d


def pass2(meta, p1):
    sp=("你是独立的机器人操作行为审查员，这是第二遍复核（全新会话）。用视频帧证据独立复核计数："
        "无帧证据的候选删除；证据不足放 uncertain 且不计入；同一连续事件不重复计数。\n\n"
        + CAT_DESC + "\n\n" + RULES + "\n\n只输出严格 JSON:\n"
        '{"video":"<task>","verified_events":[{"category":"","timestamp_start_s":0,"timestamp_end_s":0,'
        '"frame_range":"","evidence_frame_ids":[],"log_evidence":"","description":""}],'
        '"deleted_candidates":[],"uncertain":[],"counts":{'+",".join(f'"{c}":0' for c in CATS)+'},'
        '"total":0,"process_summary":""}')
    head="第一遍候选（仅供复核）:\n"+json.dumps({"events":p1.get("events",[]),"process_summary":p1.get("process_summary","")}, ensure_ascii=False)
    content=[{"type":"input_text","text":head}]+material(meta)
    body={"model":MODEL,"reasoning":{"effort":"medium"},"instructions":sp,
          "input":[{"role":"user","content":content}],"max_output_tokens":4000}
    d=api(body); return parse_json(resp_text(d)), d


def main():
    root=Path(sys.argv[1]); out=Path(sys.argv[2]); tasks=sys.argv[3:]
    out.mkdir(parents=True, exist_ok=True)
    (out/"raw").mkdir(exist_ok=True)
    for task in tasks:
        recs=sorted(root.glob(f"{task}_s0-*"))
        rec=None
        for r in reversed(recs):
            if (r/"result.json").exists(): rec=r; break
        if rec is None: print("MISSING", task); continue
        meta=prepare(rec, out/"frames"/task)
        (out/"inputs").mkdir(exist_ok=True)
        (out/"inputs"/f"{task}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        p1,d1=pass1(meta)
        (out/"raw"/f"{task}_pass1.json").write_text(json.dumps(p1,ensure_ascii=False,indent=1))
        p2,d2=pass2(meta,p1)
        (out/"raw"/f"{task}_pass2.json").write_text(json.dumps(p2,ensure_ascii=False,indent=1))
        print(task, "pass1", len(p1.get("events",[])), "pass2", p2.get("total"), flush=True)


if __name__=="__main__":
    main()
