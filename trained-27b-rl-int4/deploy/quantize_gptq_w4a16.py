"""Quantize Fast-RUA-27B-RL to W4A16 GPTQ with llmcompressor, calibrated ONLY on non-eval LIBERO images."""
import json, sys, time
from pathlib import Path
import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import GPTQModifier
from datasets import Dataset

W = Path("/media/ubuntu/新加卷1/czx-station/work/trained-27b-rl-int4")
SRC = W / "checkpoints" / "Fast-RUA-27B-RL"
DST = W / "checkpoints" / "Fast-RUA-27B-RL-W4A16-GPTQ"
IMAGES = sorted((W / "calib" / "images").glob("*.jpg"))
META = json.loads((W / "calib" / "calib_meta.json").read_text())
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 24

processor = AutoProcessor.from_pretrained(SRC)
model = AutoModelForImageTextToText.from_pretrained(SRC, dtype=torch.bfloat16, low_cpu_mem_usage=True,
                                                   use_kernels=False)
model.eval()
print("model loaded", flush=True)

items = {m["file"]: m for m in META["items"]}
rows = []
for p in IMAGES[:NS]:
    m = items[p.name]
    img = Image.open(p).convert("RGB")
    msgs = [{"role": "user", "content": [
        {"type": "image"},
        {"type": "text", "text": f"{m['instruction']}\nDescribe what the robot should do next in one sentence."}]}]
    text = processor.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
    enc = processor(text=[text], images=[img], return_tensors="pt", padding=False)
    rows.append({k: v[0] for k, v in enc.items()})
print("calib samples", len(rows), "keys", sorted(rows[0].keys()), flush=True)

def collate(batch):
    keys = batch[0].keys()
    out = {}
    for k in keys:
        vals = [b[k] for b in batch]
        if k == "pixel_values":
            out[k] = torch.stack(vals)
        elif k == "image_grid_thw":
            out[k] = torch.stack(vals)
        else:
            out[k] = torch.nn.utils.rnn.pad_sequence(vals, batch_first=True, padding_value=0)
    return out

ds = Dataset.from_list([{k: (v.numpy() if hasattr(v, "numpy") else v) for k, v in r.items()} for r in rows])
ds.set_format("torch")

IGNORE = ["lm_head", "re:.*embed_tokens.*", "re:.*visual.*",
          "re:.*conv1d.*", "re:.*norm.*", "re:.*in_proj_a.*",
          "re:.*in_proj_b.*", "re:.*A_log.*", "re:.*dt_bias.*"]
recipe = GPTQModifier(targets="Linear", scheme="W4A16", ignore=IGNORE, dampening_frac=0.01, actorder=None)
t0 = time.time()
oneshot(model=model, processor=processor, dataset=ds, recipe=recipe, max_seq_length=2048,
        num_calibration_samples=len(rows), data_collator=collate, pipeline="sequential",
        sequential_offload_device="cpu", output_dir=str(DST), save_compressed=True)
print("quantized in %.1fs" % (time.time() - t0), flush=True)
processor.save_pretrained(DST)
(W / "logs" / "quantize_done.json").write_text(json.dumps({"dst": str(DST), "n_calib": len(rows),
    "calib_source": META["source"], "calib_tasks": sorted({m["task"] for m in META["items"]}),
    "scheme": "W4A16 GPTQ (llmcompressor)", "seconds": round(time.time() - t0, 1)}, indent=1))
print("DONE", DST)
