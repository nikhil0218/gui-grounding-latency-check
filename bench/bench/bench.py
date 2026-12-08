# GUI-grounding latency check: default vs extended-reasoning prompt, same model, same tasks.
# Model: Qwen2.5-VL-3B-Instruct (open weights). Tasks: random sample of ScreenSpot (seeded).
import os, re, sys, time, json, random, subprocess
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers>=4.49", "accelerate", "qwen-vl-utils"], check=False)
import torch, pandas as pd
from datasets import load_dataset
from transformers import Qwen2_5_VLForConditionalGeneration, AutoProcessor

N_TASKS = int(os.environ.get("N_TASKS", 48))
SEED = 0
MODEL = "Qwen/Qwen2.5-VL-3B-Instruct"
MAX_PIXELS = 1024 * 28 * 28
OUT = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."

ds = load_dataset("rootsautomation/ScreenSpot", split="test")
print("dataset size", len(ds), "columns", ds.column_names)
idx = list(range(len(ds))); random.Random(SEED).shuffle(idx); idx = sorted(idx[:N_TASKS])

model = Qwen2_5_VLForConditionalGeneration.from_pretrained(MODEL, torch_dtype=torch.float16, device_map={"": 0}, attn_implementation="sdpa")
proc = AutoProcessor.from_pretrained(MODEL, min_pixels=256*28*28, max_pixels=MAX_PIXELS)
print("gpu", torch.cuda.get_device_name(0))

PROMPTS = {
 "default": 'Locate the UI element described below and output its center click point in the screenshot as (x, y) pixel coordinates, nothing else.\nElement: "{ins}"',
 "reasoning": 'Locate the UI element described below. First think step by step: describe the screen layout, list the candidate elements, and decide which one matches. Then give the center click point on the last line in the form <answer>(x, y)</answer> using pixel coordinates.\nElement: "{ins}"',
}
MAXTOK = {"default": 48, "reasoning": 768}

def parse(txt):
    m = re.findall(r"<answer>\s*\(?\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)?", txt)
    if not m: m = re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", txt)
    if not m: m = re.findall(r"\[\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\]", txt)
    return (float(m[-1][0]), float(m[-1][1])) if m else None

def run(img, ins, mode):
    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": PROMPTS[mode].format(ins=ins)}]}]
    text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda:0")
    gh, gw = inputs["image_grid_thw"][0][1].item() * 14, inputs["image_grid_thw"][0][2].item() * 14
    torch.cuda.synchronize(); t0 = time.perf_counter()
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=MAXTOK[mode], do_sample=False)
    torch.cuda.synchronize(); dt = time.perf_counter() - t0
    gen = out[0][inputs["input_ids"].shape[1]:]
    txt = proc.decode(gen, skip_special_tokens=True)
    return txt, dt, len(gen), (gw, gh)

# warmup (not recorded)
w = ds[idx[0]]; run(w["image"].convert("RGB"), w["instruction"], "default"); run(w["image"].convert("RGB"), w["instruction"], "reasoning")

rows = []
for k, i in enumerate(idx):
    ex = ds[i]; img = ex["image"].convert("RGB"); W, H = img.size
    b = ex["bbox"]; 
    bx = [b[0]*W, b[1]*H, b[2]*W, b[3]*H] if max(b) <= 1.5 else list(b)
    for mode in ("default", "reasoning"):
        txt, dt, ntok, (gw, gh) = run(img, ex["instruction"], mode)
        p = parse(txt); hit = 0; parsed = p is not None
        if p:
            px, py = p[0] * W / gw, p[1] * H / gh   # model coords are in resized-image pixels
            hit = int(bx[0] <= px <= bx[2] and bx[1] <= py <= bx[3])
        rows.append(dict(task=i, mode=mode, data_type=ex.get("data_type"), data_source=ex.get("data_source"), seconds=round(dt, 3), new_tokens=ntok, parsed=int(parsed), hit=hit, output_tail=txt[-120:].replace("\n", " ")))
    print(k + 1, "/", len(idx), rows[-2]["hit"], rows[-2]["seconds"], rows[-1]["hit"], rows[-1]["seconds"], flush=True)

df = pd.DataFrame(rows); df.to_csv(f"{OUT}/results.csv", index=False)
s = df.groupby("mode").agg(tasks=("hit", "size"), accuracy=("hit", "mean"), mean_seconds=("seconds", "mean"), median_seconds=("seconds", "median"), mean_new_tokens=("new_tokens", "mean"), parse_rate=("parsed", "mean")).round(3)
s["time_ratio_vs_default"] = (s["mean_seconds"] / s.loc["default", "mean_seconds"]).round(1)
s.to_csv(f"{OUT}/summary.csv"); print(s.to_string())
json.dump({"model": MODEL, "n_tasks": len(idx), "seed": SEED, "max_pixels": MAX_PIXELS, "gpu": torch.cuda.get_device_name(0), "max_new_tokens": MAXTOK}, open(f"{OUT}/run_config.json", "w"))
print("=====RESULTS_CSV_BEGIN"); print(df.to_csv(index=False)); print("=====RESULTS_CSV_END")
