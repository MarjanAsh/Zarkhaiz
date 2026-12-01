# NOTE: on branch modal-hunyuan3d this file is a copy of modal/hunyuan3d.py, so the existing wan22-modal
# workflow (which runs modal/wan_clips.py) makes the Hunyuan3D models. The Wan 2.2 script is on branch modal-wan22.
"""Image -> textured 3D model with Hunyuan3D-2.1 (shape + PBR paint) on a Modal GPU (Dec 1, 2026).

Run: modal run modal/hunyuan3d.py  (on GitHub: branch modal-hunyuan3d, where modal/wan_clips.py is a copy of this
file, so the existing wan22-modal workflow runs it: gh workflow run wan22-modal.yml --ref modal-hunyuan3d. The gh
token here has no `workflow` scope, so a workflow of its own could not be pushed, Dec 1.)
Jobs: modal/h3d_jobs.json. Outputs per job: modal/out/h3d21_<name>/ (input_rgba.png, shape.glb,
textured_mesh.obj/.mtl + textures, textured_mesh.glb, report.json); copy them to mascot/model3d/mesh/.

The image follows the official Dockerfile of Tencent-Hunyuan/Hunyuan3D-2.1 (CUDA 12.4 devel, Python 3.11 (Modal's 2026.10 builder has no 3.10; bpy 4.2.0 instead of 4.0),
torch 2.5.1+cu124, custom_rasterizer and the mesh painter compiled, RealESRGAN weights). Model weights (about 20 GB)
are cached in the Modal volume "hunyuan3d-models", downloaded once on CPU.
TRELLIS.2 was not used: its image encoder facebook/dinov3-vitl16 is gated with manual approval.
License: Tencent Hunyuan 3D 2.1 Community License (commercial use allowed under 1M monthly users, not in the EU, UK or
South Korea; Tencent claims no rights in outputs).
"""
import json
import time
from pathlib import Path

import modal

HERE = Path(__file__).parent
ROOT = HERE.parent

REPO = "/opt/h3d"
ARCH = "8.0;8.6;8.9;9.0"
app = modal.App("outputdm-hunyuan3d")
vol = modal.Volume.from_name("hunyuan3d-models", create_if_missing=True)

image = (
    modal.Image.from_registry("nvidia/cuda:12.4.1-devel-ubuntu22.04", add_python="3.11")
    .apt_install(
        "build-essential", "clang", "git", "wget", "unzip", "cmake", "pkg-config", "libglib2.0-0", "libgl1", "libglx0",
        "libegl1", "libgles2", "libglvnd0", "libegl1-mesa-dev", "libgl1-mesa-dev", "libxrender1", "libxi6",
        "libxkbcommon-x11-0", "libsm6", "libxext6", "libxxf86vm1", "libxfixes3", "libgomp1", "libeigen3-dev",
    )
    .env({"CUDA_HOME": "/usr/local/cuda", "TORCH_CUDA_ARCH_LIST": ARCH, "PYOPENGL_PLATFORM": "egl",
          "PYTHONUNBUFFERED": "1"})
    .pip_install("torch==2.5.1", "torchvision==0.20.1", "torchaudio==2.5.1",
                 index_url="https://download.pytorch.org/whl/cu124")
    .run_commands(
        f"git clone --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1 {REPO}",
        # the Chinese pip mirrors are slow from the US; the demo-only web server packages are not needed
        f"cd {REPO} && sed -i '/mirrors\\./d;/^gradio/d;/^fastapi/d;/^uvicorn/d;s/^bpy==4.0$/bpy==4.2.0/' requirements.txt",
        f"cd {REPO} && pip install -r requirements.txt",
        f"cd {REPO}/hy3dpaint/custom_rasterizer && CUDA_NVCC_FLAGS=-allow-unsupported-compiler "
        "pip install --no-build-isolation -e .",
        f"cd {REPO}/hy3dpaint/DifferentiableRenderer && c++ -O3 -Wall -shared -std=c++11 -fPIC "
        "$(python -m pybind11 --includes) mesh_inpaint_processor.cpp -o mesh_inpaint_processor"
        "$(python -c 'import sysconfig;print(sysconfig.get_config_var(\"EXT_SUFFIX\"))')",
        f"mkdir -p {REPO}/hy3dpaint/ckpt && wget -q "
        "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth -P "
        f"{REPO}/hy3dpaint/ckpt",
        # path fixes from the official Dockerfile
        f"cd {REPO}/hy3dpaint && sed -i 's/self\\.multiview_cfg_path = \"cfgs\\/hunyuan-paint-pbr\\.yaml\"/"
        "self.multiview_cfg_path = \"hy3dpaint\\/cfgs\\/hunyuan-paint-pbr.yaml\"/' textureGenPipeline.py",
        f"cd {REPO}/hy3dpaint/utils && sed -i 's/custom_pipeline = config\\.custom_pipeline/custom_pipeline = "
        "os.path.join(os.path.dirname(__file__),\"..\",\"hunyuanpaintpbr\")/' multiview_utils.py",
        # last, so the compiled layers above stay cached: lightning_fabric imports pkg_resources, which new
        # setuptools no longer ships (an earlier pin before the rasterizer build broke bdist_wheel)
        "pip install 'setuptools<70' wheel",
    )
    .env({"HF_HOME": "/models/hf", "HY3DGEN_MODELS": "/models/hy3dgen", "HF_HUB_DISABLE_PROGRESS_BARS": "1"})
)


@app.function(image=image, volumes={"/models": vol}, cpu=4, memory=8192, timeout=3600)
def download_models() -> str:
    marker = Path("/models/.h3d21_complete")
    if marker.exists():
        return "cached"
    from huggingface_hub import snapshot_download

    t = time.time()
    snapshot_download("tencent/Hunyuan3D-2.1",
                      allow_patterns=["hunyuan3d-dit-v2-1/*", "hunyuan3d-vae-v2-1/*", "hunyuan3d-paintpbr-v2-1/*"])
    snapshot_download("facebook/dinov2-giant")
    marker.write_text("ok")
    vol.commit()
    return f"downloaded in {time.time() - t:.0f}s"


@app.function(image=image, gpu="L40S", volumes={"/models": vol}, timeout=3600, max_containers=1)
def make(job: dict, img_bytes: bytes) -> dict:
    import io
    import os
    import sys

    import torch
    from PIL import Image

    os.chdir(REPO)
    for p in (REPO, f"{REPO}/hy3dshape", f"{REPO}/hy3dpaint"):
        sys.path.insert(0, p)
    try:
        from torchvision_fix import apply_fix
        apply_fix()
    except Exception as e:  # noqa: BLE001
        print("torchvision fix:", e, flush=True)

    out = Path("/tmp/out")
    out.mkdir(exist_ok=True)
    rep = {"name": job["name"], "gpu": torch.cuda.get_device_name(0)}
    t = time.time()

    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
    from hy3dshape.rembg import BackgroundRemover
    from hy3dshape.postprocessors import DegenerateFaceRemover, FloaterRemover

    img = Image.open(io.BytesIO(img_bytes))
    if img.mode != "RGBA" or img.getextrema()[3][0] == 255:
        img = BackgroundRemover()(img.convert("RGB"))
    img.save(out / "input_rgba.png")

    shape = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained("tencent/Hunyuan3D-2.1")
    mesh = shape(image=img, num_inference_steps=job.get("steps", 50), guidance_scale=job.get("guidance", 5.0),
                 octree_resolution=job.get("octree", 384), num_chunks=job.get("chunks", 200000),
                 generator=torch.Generator().manual_seed(job.get("seed", 1234)))[0]
    mesh = DegenerateFaceRemover()(FloaterRemover()(mesh))
    mesh.export(out / "shape.glb")
    rep["shape_s"] = round(time.time() - t, 1)
    rep["shape_faces"] = int(mesh.faces.shape[0])
    vol.commit()
    del shape
    torch.cuda.empty_cache()

    t = time.time()
    try:  # a paint failure must not lose the shape: everything in /tmp/out is returned either way
        from textureGenPipeline import Hunyuan3DPaintConfig, Hunyuan3DPaintPipeline

        conf = Hunyuan3DPaintConfig(job.get("views", 6), job.get("tex_res", 512))
        conf.realesrgan_ckpt_path = f"{REPO}/hy3dpaint/ckpt/RealESRGAN_x4plus.pth"
        conf.multiview_cfg_path = f"{REPO}/hy3dpaint/cfgs/hunyuan-paint-pbr.yaml"
        conf.custom_pipeline = f"{REPO}/hy3dpaint/hunyuanpaintpbr"
        paint = Hunyuan3DPaintPipeline(conf)
        paint(mesh_path=str(out / "shape.glb"), image_path=str(out / "input_rgba.png"),
              output_mesh_path=str(out / "textured_mesh.obj"), save_glb=True)
    except Exception:  # noqa: BLE001
        import traceback
        rep["paint_error"] = traceback.format_exc()[-3000:]
        print("paint:", rep["paint_error"], flush=True)
    rep["paint_s"] = round(time.time() - t, 1)
    if (out / "textured_mesh.obj").exists() and not (out / "textured_mesh.glb").exists():
        import trimesh
        trimesh.load(out / "textured_mesh.obj").export(out / "textured_mesh_trimesh.glb")
    vol.commit()
    rep["files"] = {p.name: p.stat().st_size for p in sorted(out.iterdir()) if p.is_file()}
    return {"report": rep, "files": {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}}


@app.local_entrypoint()
def main():
    cfg = json.loads((HERE / "h3d_jobs.json").read_text())  # read here: the GPU container has no local files
    out_root = HERE / "out"
    report = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "jobs": []}
    report["download"] = download_models.remote()
    print("models:", report["download"], flush=True)
    for job in cfg["jobs"]:
        dst = out_root / f"h3d21_{job['name']}"
        if (dst / "report.json").exists():
            print("skip", job["name"], flush=True)
            continue
        try:
            res = make.remote(job, (ROOT / job["image"]).read_bytes())
        except Exception as e:  # noqa: BLE001
            print("job failed:", job["name"], repr(e)[:2000], flush=True)
            report["jobs"].append({"name": job["name"], "error": repr(e)[:2000]})
            continue
        dst.mkdir(parents=True, exist_ok=True)
        for name, data in res["files"].items():
            (dst / name).write_bytes(data)
        (dst / "report.json").write_text(json.dumps(res["report"], indent=2))
        print(job["name"], json.dumps(res["report"]), flush=True)
        report["jobs"].append(res["report"])
    report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (out_root / "h3d_report.json").write_text(json.dumps(report, indent=2))
