"""Make one image-to-video clip per founder-script line with Wan 2.2 TI2V-5B on Modal.

Every clip starts from the same first frame (mascot/anim/raw/master.png, cropped to 9:16),
so the character stays the same man in every clip.

Run (GitHub Actions does this):  modal run modal/wan_clips.py
Outputs: modal/out/lineNN.mp4 and modal/out/report.json
"""
import json
import os
import time
from pathlib import Path

import modal

HERE = Path(__file__).parent
CFG = json.loads((HERE / "jobs.json").read_text())

MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
MODEL_DIR = "/models/wan22-ti2v-5b"

app = modal.App("outputdm-wan22-clips")
vol = modal.Volume.from_name("wan22-models", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install(
        "torch",
        "diffusers==0.43.0",
        "transformers>=4.56",
        "accelerate",
        "ftfy",
        "imageio",
        "imageio-ffmpeg",
        "huggingface_hub[hf_xet]",
        "pillow",
        "numpy",
        "requests",
    )
    .env({"HF_HUB_DISABLE_PROGRESS_BARS": "1"})
    .add_local_file(str(HERE / "jobs.json"), "/root/jobs.json")
)

NEGATIVE = (
    "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
    "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，"
    "手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走, slim body, different person, text, watermark"
)


@app.function(image=image, volumes={"/models": vol}, cpu=4, memory=8192, timeout=3600)
def download_model() -> str:
    marker = Path(MODEL_DIR) / ".complete"
    if marker.exists():
        return "cached"
    from huggingface_hub import snapshot_download

    t = time.time()
    snapshot_download(
        MODEL_ID,
        local_dir=MODEL_DIR,
        allow_patterns=["model_index.json", "scheduler/*", "text_encoder/*", "tokenizer/*", "transformer/*", "vae/*"],
    )
    marker.write_text("ok")
    vol.commit()
    return f"downloaded in {time.time() - t:.0f}s"


@app.cls(image=image, gpu="H100", volumes={"/models": vol}, timeout=1800, max_containers=1, scaledown_window=60)
class Gen:
    @modal.enter()
    def load(self):
        import io

        import requests
        import torch
        from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
        from PIL import Image

        t = time.time()
        vae = AutoencoderKLWan.from_pretrained(MODEL_DIR, subfolder="vae", torch_dtype=torch.float32)
        self.pipe = WanImageToVideoPipeline.from_pretrained(MODEL_DIR, vae=vae, torch_dtype=torch.bfloat16).to("cuda")

        # Same first frame for every clip: master.png centre-cropped to 9:16, resized to 704x1280.
        im = Image.open(io.BytesIO(requests.get(CFG["master_url"], timeout=60).content)).convert("RGB")
        w, h = im.size
        W, H = CFG["width"], CFG["height"]
        cw = round(h * W / H)
        x0 = (w - cw) // 2
        self.first = im.crop((x0, 0, x0 + cw, h)).resize((W, H), Image.LANCZOS)
        self.load_s = time.time() - t

    @modal.method()
    def run(self, job: dict) -> dict:
        import tempfile

        import torch
        from diffusers.utils import export_to_video

        t = time.time()
        prompt = f"{CFG['character']} {job['action']} {CFG['style']}"
        frames = self.pipe(
            image=self.first,
            prompt=prompt,
            negative_prompt=NEGATIVE,
            height=CFG["height"],
            width=CFG["width"],
            num_frames=CFG["num_frames"],
            num_inference_steps=CFG["steps"],
            guidance_scale=CFG["guidance"],
            generator=torch.Generator("cuda").manual_seed(job["seed"]),
        ).frames[0]
        path = tempfile.mktemp(suffix=".mp4")
        export_to_video(frames, path, fps=24)
        data = Path(path).read_bytes()
        return {"name": job["name"], "mp4": data, "gen_s": round(time.time() - t, 1), "load_s": round(self.load_s, 1)}


@app.local_entrypoint()
def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    report = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "model": MODEL_ID, "clips": []}
    report["download"] = download_model.remote()
    (out / "report.json").write_text(json.dumps(report, indent=2))
    print("model:", report["download"], flush=True)

    done = {p.stem for p in out.glob("line*.mp4")}
    todo = [j for j in CFG["jobs"] if j["name"] not in done]
    print(f"clips to make: {[j['name'] for j in todo]}", flush=True)

    for res in (Gen().run.map(todo, return_exceptions=True) if todo else []):
        if isinstance(res, Exception):
            print("clip failed:", repr(res), flush=True)
            report["clips"].append({"error": repr(res)[:2000]})
            continue
        (out / f"{res['name']}.mp4").write_bytes(res["mp4"])
        print(f"{res['name']}: {len(res['mp4'])} bytes, {res['gen_s']}s", flush=True)
        report["clips"].append({k: v for k, v in res.items() if k != "mp4"})
        (out / "report.json").write_text(json.dumps(report, indent=2))

    report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (out / "report.json").write_text(json.dumps(report, indent=2))
