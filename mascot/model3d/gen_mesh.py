"""Image -> textured 3D model (GLB) on a free Hugging Face Space (Dec 1, 2026).

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/gen_mesh.py <image> <out.glb> [--seed N] [--res 1024]
                                                                               [--space microsoft/TRELLIS.2]
The image goes to the public Space (the user allowed this on Dec 1). HF_TOKEN in the environment gives the user's own
ZeroGPU quota; without it the anonymous quota applies (small). Env: uv venv ~/.video-pipeline/venvs/char3d
(gradio_client, trimesh, pillow, numpy).
TRELLIS.2 API (Space, Dec 2026): /start_session, /preprocess_image (background removal), /image_to_3d (sampler
settings), /extract_glb (decimation_target, texture_size). The calls share one session, so one Client is used.
"""
import argparse, os, shutil, time
from gradio_client import Client, handle_file

ap = argparse.ArgumentParser()
ap.add_argument("image"); ap.add_argument("out")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--res", default="1024", choices=["512", "1024", "1536"])
ap.add_argument("--faces", type=int, default=300000)
ap.add_argument("--tex", type=int, default=2048)
ap.add_argument("--space", default="microsoft/TRELLIS.2")
a = ap.parse_args()

t0 = time.time()
c = Client(a.space, token=os.environ.get("HF_TOKEN") or None, verbose=False)
c.predict(api_name="/start_session")
pre = c.predict(handle_file(a.image), api_name="/preprocess_image")
pre_path = pre if isinstance(pre, str) else pre.get("path")
shutil.copy(pre_path, os.path.splitext(a.out)[0] + "_input.png")
print("preprocessed", round(time.time() - t0), "s", flush=True)
c.predict(image=handle_file(pre_path), seed=a.seed, resolution=a.res, api_name="/image_to_3d")
print("generated", round(time.time() - t0), "s", flush=True)
glb, dl = c.predict(decimation_target=a.faces, texture_size=a.tex, api_name="/extract_glb")
src = dl if isinstance(dl, str) else glb
shutil.copy(src, a.out)
print("saved", a.out, os.path.getsize(a.out), "bytes", round(time.time() - t0), "s", flush=True)
