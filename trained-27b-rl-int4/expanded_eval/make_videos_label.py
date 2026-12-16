#!/usr/bin/env python3
"""Render one annotated MP4 per LIBERO task record (model label from $VIDEO_MODEL_LABEL).

Label: 基础 Qwen4-35B-A3B + Fast-RUA Harness (base model, not SFT/RL).
Shows: model reply, Python tool code, execution output, simulation views, result.
"""
import json, subprocess, sys, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
LABEL = os.environ.get("VIDEO_MODEL_LABEL", "基础 Qwen4-35B-A3B + Fast-RUA Harness")
RESULT_LABEL = os.environ.get("VIDEO_RESULT_LABEL", "")
FPS = 10
FONT_CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_CJK_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (13, 17, 23)
PANEL = (22, 27, 34)
HEADER = (28, 36, 48)
FG = (230, 237, 243)
DIM = (139, 148, 158)
ACCENT = (88, 166, 255)
OK = (46, 160, 67)
BAD = (210, 60, 60)
CODE_BG = (18, 22, 28)


def _load_cjk(size, bold=False):
    path = FONT_CJK_B if bold else FONT_CJK
    for i in range(12):
        try:
            f = ImageFont.truetype(path, size, index=i)
            if "SC" in (f.getname()[0] or ""):
                return f
        except Exception:
            break
    return ImageFont.truetype(path, size)


def mono(size, bold=False):
    return ImageFont.truetype(FONT_MONO_B if bold else FONT_MONO, size)


def wrap(draw, text, font, max_w):
    """Greedy wrap by measured width (works for CJK and latin)."""
    out = []
    for raw in (text or "").splitlines() or [""]:
        if not raw:
            out.append("")
            continue
        line = ""
        for ch in raw:
            if draw.textlength(line + ch, font=font) <= max_w:
                line += ch
            else:
                if line:
                    out.append(line)
                line = ch
                if draw.textlength(line, font=font) > max_w:
                    # extremely long single token: hard chop
                    buf = ""
                    for c in line:
                        if draw.textlength(buf + c, font=font) <= max_w:
                            buf += c
                        else:
                            out.append(buf); buf = c
                    line = buf
        out.append(line)
    return out


def draw_lines(draw, lines, x, y, font, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def fit_image(path, size):
    im = Image.open(path).convert("RGB")
    return im.resize((size, size), Image.LANCZOS)


def slide_intro(rec, res):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f_big = _load_cjk(40, bold=True)
    f_mid = _load_cjk(26)
    f_small = _load_cjk(21)
    badge = (OK if res.get("success") else BAD)
    label = "成功" if res.get("success") else "失败"
    d.rectangle([0, 0, W, 96], fill=HEADER)
    d.text((36, 22), LABEL, font=f_big, fill=FG)
    d.rectangle([W - 210, 24, W - 30, 72], fill=badge)
    d.text((W - 190, 32), label, font=f_mid, fill=(255, 255, 255))
    y = 150
    d.text((60, y), f"LIBERO · {res.get('task')} · seed {res.get('seed')} · profile=libero", font=f_mid, fill=ACCENT); y += 64
    instr = res.get("instruction") or ""
    for ln in wrap(d, "任务: " + instr, f_mid, W - 120):
        d.text((60, y), ln, font=f_mid, fill=FG); y += 40
    y += 28
    stats = [
        f"结果: {label}    步数: {res.get('step')} / {res.get('step_limit')}    决策轮数: {res.get('turns')}    结束原因: {res.get('end')}",
        f"tokens: prompt={res.get('tokens',{}).get('prompt')} completion={res.get('tokens',{}).get('completion')} cached={res.get('tokens',{}).get('cached')}",
        f"总耗时: {res.get('seconds')}s    模型: Qwen4-35B-A3B (base)    Harness: rua_harness {res.get('rua_harness')}",
    ]
    for s in stats:
        for ln in wrap(d, s, f_small, W - 120):
            d.text((60, y), ln, font=f_small, fill=DIM); y += 34
    y += 20
    fin = res.get("finish") or {}
    if fin.get("summary"):
        d.text((60, y), "模型 finish 总结:", font=f_small, fill=ACCENT); y += 34
        for ln in wrap(d, str(fin.get("summary")), f_small, W - 120)[:6]:
            d.text((60, y), ln, font=f_small, fill=FG); y += 32
    return im


def slide_cell(cell, reply, res, ag_path, wr_path, total):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f_small = _load_cjk(18)
    f_lbl = _load_cjk(20, bold=True)
    f_txt = _load_cjk(20)
    f_code = mono(17)
    f_out = mono(15)
    # header
    d.rectangle([0, 0, W, 64], fill=HEADER)
    d.text((24, 14), LABEL, font=_load_cjk(26, bold=True), fill=FG)
    badge = OK if res.get("success") else BAD
    bt = "成功" if res.get("success") else "失败"
    d.rectangle([W - 250, 14, W - 20, 52], fill=badge)
    d.text((W - 230, 20), f"{bt} · {res.get('step')}/{res.get('step_limit')}步", font=f_small, fill=(255,255,255))
    d.text((W - 790, 20), f"{res.get('task')} · seed {res.get('seed')}", font=_load_cjk(20), fill=DIM)
    # sim area
    ag = fit_image(ag_path, 540)
    im.paste(ag, (28, 86))
    d.text((28, 632), "agentview", font=f_small, fill=DIM)
    wr = fit_image(wr_path, 220)
    im.paste(wr, (28, 660))
    d.text((256, 660), "wrist", font=f_small, fill=DIM)
    # right panel
    px0 = 600
    d.rectangle([px0 - 12, 80, W - 16, H - 16], fill=PANEL)
    x = px0
    y = 92
    mw = W - 16 - 20 - x
    turn = cell.get("turn")
    secs = cell.get("seconds")
    hdr = f"第 {cell.get('cell')} / {total} 个 Python 单元  ·  turn {turn}  ·  执行 {secs}s  ·  step {cell.get('step_before')}→{cell.get('step_after')}"
    d.text((x, y), hdr, font=f_lbl, fill=ACCENT); y += 36
    # model reply
    d.text((x, y), "模型回复", font=f_lbl, fill=DIM); y += 30
    text = (reply.get("text") or "").strip() if reply else ""
    if not text:
        text = "（本回合无文本回复，直接发起工具调用：" + ", ".join(reply.get("calls") or ["python"]) + "）"
    lines = wrap(d, text, f_txt, mw)[:5]
    y = draw_lines(d, lines, x, y, f_txt, FG, 30) + 10
    # code
    d.text((x, y), "Python 工具调用 (code)", font=f_lbl, fill=DIM); y += 30
    code = (cell.get("code") or "").strip()
    code_lines = wrap(d, code, f_code, mw)
    max_code = 20
    shown = code_lines[:max_code]
    if len(code_lines) > max_code:
        shown[-1] = shown[-1][:-3] + "..."
    code_h = len(shown) * 24 + 16
    d.rectangle([x - 6, y - 4, x + mw + 6, y + code_h], fill=CODE_BG)
    y = draw_lines(d, shown, x + 4, y + 4, f_code, (201, 209, 217), 24) + 16
    # output
    if y < H - 150:
        d.text((x, y), "执行输出", font=f_lbl, fill=DIM); y += 30
        out = (cell.get("output") or "").strip()
        if cell.get("error"):
            out = (out + "\n" + str(cell.get("error"))).strip()
        ols = wrap(d, out, f_out, mw)
        max_o = max(1, (H - 30 - y) // 22)
        shown_o = ols[:max_o]
        if len(ols) > max_o:
            shown_o[-1] = shown_o[-1][:-3] + "..."
        draw_lines(d, shown_o, x, y, f_out, (156, 220, 254), 22)
    return im


def slide_outro(res, n_cells):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f_big = _load_cjk(34, bold=True)
    f_mid = _load_cjk(24)
    f_small = _load_cjk(20)
    ok = res.get("success")
    d.rectangle([0, 0, W, 96], fill=HEADER)
    d.text((36, 24), LABEL, font=f_big, fill=FG)
    d.rectangle([W - 210, 24, W - 30, 72], fill=(OK if ok else BAD))
    d.text((W - 185, 32), "成功" if ok else "失败", font=f_mid, fill=(255, 255, 255))
    y = 150
    d.text((60, y), f"任务: {res.get('task')}  ·  seed {res.get('seed')}  ·  instruction: {res.get('instruction')}", font=f_mid, fill=FG); y += 56
    tc = res.get("tokens", {})
    for s in [
        f"结果: {'成功' if ok else '失败'}  ·  step {res.get('step')}/{res.get('step_limit')}  ·  end={res.get('end')}  ·  决策轮数 {res.get('turns')}  ·  Python 单元 {n_cells}",
        f"tokens: prompt={tc.get('prompt')}  completion={tc.get('completion')}  cached={tc.get('cached')}  reasoning={tc.get('reasoning')}",
        f"总耗时: {res.get('seconds')} s (sim open {res.get('open_s')} s)  ·  pictures shown={res.get('pictures',{}).get('shown')}  dropped={res.get('pictures',{}).get('dropped')}",
        f"robot calls: {json.dumps(res.get('robot_calls', {}), ensure_ascii=False)}",
    ]:
        for ln in wrap(d, s, f_small, W - 120):
            d.text((60, y), ln, font=f_small, fill=DIM); y += 32
    y += 20
    fin = res.get("finish") or {}
    verdict = res.get("verdict") or {}
    if fin.get("summary"):
        d.text((60, y), f"模型 finish ({fin.get('status')}):", font=f_mid, fill=ACCENT); y += 40
        for ln in wrap(d, str(fin.get("summary")), f_small, W - 120)[:8]:
            d.text((60, y), ln, font=f_small, fill=FG); y += 32
    elif res.get("errors"):
        d.text((60, y), "errors: " + "; ".join(map(str, res["errors"]))[:300], font=f_small, fill=BAD); y += 32
    return im


def render(rec_dir, out_path, cell_seconds=2.4):
    rec = Path(rec_dir)
    res = json.loads((rec / "result.json").read_text())
    cells = [json.loads(l) for l in (rec / "cells.jsonl").read_text().splitlines() if l.strip()]
    replies = {}
    for l in (rec / "events.jsonl").read_text().splitlines():
        if not l.strip():
            continue
        e = json.loads(l)
        if e.get("kind") == "reply":
            replies[e.get("turn")] = e
    # simulation frames
    ag = rec / "pictures" / "001_start_agentview.jpg"
    wr = rec / "pictures" / "002_start_wrist.jpg"
    slides = [(slide_intro(rec, res), 3.5)]
    for c in cells:
        n = c.get("cell")
        fa = rec / "frames" / f"cell{n:03d}_agentview.jpg"
        fw = rec / "frames" / f"cell{n:03d}_wrist.jpg"
        if fa.exists():
            ag = fa
        if fw.exists():
            wr = fw
        rep = replies.get(c.get("turn"), {})
        slides.append((slide_cell(c, rep, res, ag, wr, len(cells)), cell_seconds))
    slides.append((slide_outro(res, len(cells)), 4.5))
    # encode
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(out_path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = 0
    for img, dur in slides:
        raw = img.tobytes()
        n = max(1, int(round(dur * FPS)))
        for _ in range(n):
            p.stdin.write(raw)
        total += n
    p.stdin.close()
    rc = p.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed {rc}")
    return total / FPS, len(slides)


if __name__ == "__main__":
    rec_dirs = sys.argv[1:]
    for d in rec_dirs:
        out = os.path.join(d, "video.mp4")
        dur, n = render(d, out)
        print(json.dumps({"record": d, "video": out, "seconds": round(dur, 1), "slides": n}, ensure_ascii=False))
