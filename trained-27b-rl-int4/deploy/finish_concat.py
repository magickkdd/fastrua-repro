import hashlib, os, shutil, sys
from pathlib import Path
B = Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/checkpoints/Fast-RUA-27B-RL")
name = "model-00001-of-00002.safetensors"
final = B / name
partdir = B / "_parts" / name
parts = sorted(partdir.glob("part_*"))
TOTAL = 49894746016
EXPECTED = "82a9f8e10fc5ea16a5896ea3bd2fd53334b2e06a8025868c69598b27d3915c60"
CHUNK = 3118421626
assert len(parts) == 16, len(parts)
for i, p in enumerate(parts):
    sz = p.stat().st_size
    want = CHUNK if i < 15 else TOTAL - 15 * CHUNK
    assert sz == want, (p, sz, want)
if final.exists():
    print("removing partial final", final.stat().st_size, flush=True)
    final.unlink()
h = hashlib.sha256()
with open(final, "wb") as out:
    for i, p in enumerate(parts):
        print(f"append part {i} ({p.stat().st_size})", flush=True)
        with open(p, "rb") as f:
            while True:
                b = f.read(1 << 24)
                if not b: break
                out.write(b); h.update(b)
        p.unlink()
print("final size", final.stat().st_size, "sha256", h.hexdigest(), "OK" if h.hexdigest() == EXPECTED else "MISMATCH")
assert final.stat().st_size == TOTAL and h.hexdigest() == EXPECTED
# remove parts dirs
shutil.rmtree(B / "_parts", ignore_errors=True)
print("DONE; parts dir removed")
