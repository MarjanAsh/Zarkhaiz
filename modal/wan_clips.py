# NOTE: on branch modal-lipsync this file is a copy of modal/lipsync.py, so the existing wan22-modal workflow runs it.
"""Lip-sync an existing clip to a voice line with LatentSync 1.6 on a Modal GPU (Dec 1, 2026).

Run: modal run modal/lipsync.py (on GitHub: branch modal-lipsync, where modal/wan_clips.py is a copy of this file so the
existing wan22-modal workflow runs it: gh workflow run wan22-modal.yml --ref modal-lipsync).
Jobs: modal/lipsync_jobs.json ({name, video, audio, steps, guidance}); inputs in modal/in/. Output: modal/out/lipsync_<name>.mp4.
LatentSync (ByteDance, Apache-2.0) redraws only the mouth area of each frame from the audio; it works at 25 fps and
needs a frontal face. Weights (about 5 GB) are cached in the Modal volume "latentsync-models".
"""
import json
import subprocess
import time
from pathlib import Path

import modal

HERE = Path(__file__).parent
REPO = "/opt/latentsync"
app = modal.App("outputdm-lipsync")
vol = modal.Volume.from_name("latentsync-models", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git", "libgl1", "libglib2.0-0", "build-essential", "clang")
    .pip_install("torch==2.5.1", "torchvision==0.20.1", extra_index_url="https://download.pytorch.org/whl/cu121")
    .run_commands(
        f"git clone --depth 1 https://github.com/bytedance/LatentSync {REPO}",
        f"cd {REPO} && sed -i '/^gradio/d;/^torch==/d;/^torchvision==/d;/extra-index-url/d' requirements.txt && pip install cython && pip install -r requirements.txt",
        f"rm -rf {REPO}/checkpoints && ln -s /models/latentsync {REPO}/checkpoints",
    )
    .env({"HF_HOME": "/models/hf", "HF_HUB_DISABLE_PROGRESS_BARS": "1"})
)


@app.function(image=image, volumes={"/models": vol}, cpu=4, memory=8192, timeout=3600)
def download_models() -> str:
    root = Path("/models/latentsync"); root.mkdir(parents=True, exist_ok=True)
    if (root / "latentsync_unet.pt").exists() and (root / "whisper/tiny.pt").exists():
        return "cached"
    from huggingface_hub import hf_hub_download
    t = time.time()
    for f in ("latentsync_unet.pt", "whisper/tiny.pt"):
        hf_hub_download("ByteDance/LatentSync-1.6", f, local_dir=str(root))
    vol.commit()
    return f"downloaded in {time.time() - t:.0f}s"


@app.function(image=image, gpu="L40S", volumes={"/models": vol}, timeout=3600, max_containers=1)
def sync(job: dict, video: bytes, audio: bytes) -> dict:
    w = Path("/tmp/w"); w.mkdir(exist_ok=True)
    (w / "in.mp4").write_bytes(video); (w / "in.wav").write_bytes(audio)
    t = time.time()
    cmd = ["python", "-m", "scripts.inference", "--unet_config_path", "configs/unet/stage2_512.yaml",
           "--inference_ckpt_path", "checkpoints/latentsync_unet.pt", "--inference_steps", str(job.get("steps", 30)),
           "--guidance_scale", str(job.get("guidance", 1.5)), "--seed", str(job.get("seed", 1247)),
           "--video_path", str(w / "in.mp4"), "--audio_path", str(w / "in.wav"), "--video_out_path", str(w / "out.mp4")]
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    vol.commit()
    log = (r.stdout[-3000:] + "\n" + r.stderr[-6000:])
    out = (w / "out.mp4").read_bytes() if (w / "out.mp4").exists() else b""
    return {"name": job["name"], "mp4": out, "seconds": round(time.time() - t, 1), "returncode": r.returncode, "log": log}


@app.local_entrypoint()
def main():
    cfg = json.loads((HERE / "lipsync_jobs.json").read_text())
    out = HERE / "out"; out.mkdir(exist_ok=True)
    report = {"download": download_models.remote(), "jobs": []}
    print("models:", report["download"], flush=True)
    for job in cfg["jobs"]:
        dst = out / f"lipsync_{job['name']}.mp4"
        if dst.exists():
            print("skip", job["name"]); continue
        try:
            res = sync.remote(job, (HERE / job["video"]).read_bytes(), (HERE / job["audio"]).read_bytes())
        except Exception as e:  # noqa: BLE001
            print("job failed:", job["name"], repr(e)[:2000], flush=True); report["jobs"].append({"name": job["name"], "error": repr(e)[:2000]}); continue
        if res["mp4"]:
            dst.write_bytes(res["mp4"])
        print(job["name"], "returncode", res["returncode"], "seconds", res["seconds"], "bytes", len(res["mp4"]), flush=True)
        if res["returncode"] != 0 or not res["mp4"]:
            print(res["log"], flush=True)
        report["jobs"].append({k: v for k, v in res.items() if k not in ("mp4",)} | {"bytes": len(res["mp4"])})
    (out / "lipsync_report.json").write_text(json.dumps(report, indent=2))
