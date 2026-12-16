#!/usr/bin/env python3
"""Resumable parallel downloader for the official Fast-RUA-27B-RL BF16 checkpoint from ModelScope."""
import hashlib, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

REPO = "haodong123/Fast-RUA-27B-RL"
REV = "master"
BASE = "https://www.modelscope.cn/api/v1/models/haodong123/Fast-RUA-27B-RL/repo?Revision=master&FilePath="
OUT = Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/checkpoints/Fast-RUA-27B-RL")
PARTS = OUT / "_parts"
LOG = Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/logs/download_checkpoint.log")


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def get_files():
    req = urllib.request.Request(f"https://www.modelscope.cn/api/v1/models/{REPO}/repo/files?Revision={REV}&Root=",
                                 headers={"User-Agent": "curl/8"})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    return {f["Name"]: (int(f["Size"]), f.get("Sha256", "")) for f in d["Data"]["Files"]}


def fetch_range(url, start, end, out: Path, retries=30):
    expected = end - start + 1
    attempt = 0
    while True:
        have = out.stat().st_size if out.exists() else 0
        if have >= expected:
            return
        attempt += 1
        if attempt > retries:
            raise RuntimeError(f"range {start}-{end} failed after {retries} tries")
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8", "Range": f"bytes={start + have}-{end}"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                if r.status != 206 and not (start + have == 0 and r.status == 200):
                    raise RuntimeError(f"unexpected status {r.status}")
                with open(out, "ab") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
        except Exception as e:
            log(f"  retry {attempt}: {type(e).__name__}: {str(e)[:120]}")
            time.sleep(min(5 * attempt, 30))


def download_big(name, size, sha, nparts):
    url = BASE + name
    final = OUT / name
    if final.exists() and final.stat().st_size == size and sha and file_sha256(final) == sha:
        log(f"{name}: already complete")
        return
    partdir = PARTS / name
    partdir.mkdir(parents=True, exist_ok=True)
    chunk = (size + nparts - 1) // nparts
    ranges = []
    for i in range(nparts):
        s = i * chunk
        e = min(size - 1, s + chunk - 1)
        if s > e:
            break
        ranges.append((i, s, e, partdir / f"part_{i:03d}"))
    log(f"{name}: {size} bytes, {len(ranges)} parts, {chunk} bytes/part")
    with ThreadPoolExecutor(max_workers=len(ranges)) as ex:
        futs = [ex.submit(fetch_range, url, s, e, p) for _, s, e, p in ranges]
        for fu in futs:
            fu.result()
    for i, s, e, p in ranges:
        got = p.stat().st_size if p.exists() else 0
        if got != e - s + 1:
            raise RuntimeError(f"part {i} size {got} != {e - s + 1}")
    log(f"{name}: parts done, concatenating...")
    with open(final, "wb") as out:
        for i, s, e, p in ranges:
            with open(p, "rb") as f:
                while True:
                    b = f.read(1 << 24)
                    if not b:
                        break
                    out.write(b)
    if sha:
        got = file_sha256(final)
        log(f"{name}: sha256 {got} expected {sha} {'OK' if got == sha else 'MISMATCH'}")
        if got != sha:
            raise RuntimeError("sha256 mismatch")
    log(f"{name}: complete")


def file_sha256(path: Path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "_parts").mkdir(exist_ok=True)
    files = get_files()
    log(f"files: {len(files)}")
    # small files first
    for name, (size, sha) in files.items():
        if name.endswith(".safetensors"):
            continue
        dst = OUT / name
        if dst.exists() and dst.stat().st_size == size:
            continue
        url = BASE + name
        for _ in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=120) as r:
                    dst.write_bytes(r.read())
                break
            except Exception as e:
                log(f"  small {name} retry: {e}")
                time.sleep(3)
        if sha and file_sha256(dst) != sha:
            log(f"WARN small {name} sha mismatch")
        log(f"small {name}: {dst.stat().st_size if dst.exists() else 'MISSING'}")
    big = sorted([(n, s, h) for n, (s, h) in files.items() if n.endswith(".safetensors")], key=lambda x: x[1])
    for name, size, sha in big:
        nparts = 6 if size < 10_000_000_000 else 16
        download_big(name, size, sha, nparts)
    (OUT / "_revision.json").write_text(json.dumps({"repo": REPO, "revision": REV, "revision_sha": "8a223c4803cea925b28d26334f27de504bcc4a06", "source": "https://www.modelscope.cn/models/haodong123/Fast-RUA-27B-RL"}, indent=1))
    log("ALL_DONE")


if __name__ == "__main__":
    main()
