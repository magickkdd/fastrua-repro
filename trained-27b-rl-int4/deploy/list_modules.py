from transformers import AutoModelForImageTextToText
import torch, sys
m = AutoModelForImageTextToText.from_pretrained(
    "/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4/checkpoints/Fast-RUA-27B-RL",
    dtype=torch.bfloat16, low_cpu_mem_usage=True, use_kernels=False)
names = [(n, tuple(p.shape)) for n, p in m.named_parameters()]
print("n_params", len(names))
import collections, re
pref = collections.Counter()
for n, s in names:
    pref[re.sub(r"\.\d+\.", ".N.", n)] += 1
for p in sorted(pref)[:80]:
    print(p, pref[p])
print("--- linear-ish sample ---")
for n, s in names:
    if n.endswith("weight") and len(s) >= 2 and ("proj" in n or "mlp" in n or "lm_head" in n or "embed" in n):
        print(n, s)
