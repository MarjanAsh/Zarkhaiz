# Real 3D model of the v2 character (from Dec 1, 2026)

The user's choice (Nov 29): the v2 character (`mascot/anim/raw_v2/new_master.png`) as a REAL 3D model (mesh +
skeleton, any angle, natural arms), free route first. Go-ahead for steps 1-3 on Dec 1 ("Haan, shuru karo"): Blender
install, images through the ChatGPT bridge, upload of the views to a public Hugging Face Space.

## Steps
1. `gen_views.py`: A-pose views through the ChatGPT (Codex) bridge, as edits of the master (front) and of the front
   A-pose (left, right, back). `check_views.py` compares them with the master and writes `views/sheet.jpg`.
2. `gen_mesh.py`: image -> textured GLB on the free `microsoft/TRELLIS.2` Space (gradio_client, env
   `~/.video-pipeline/venvs/char3d`).
3. `turntable.py` (Blender 5.3, `blender -b -P ...`): stills front, 3/4, side, back and a face zoom for approval.

## Tools on the Mac
- Blender 5.3.0 (Homebrew cask, `/opt/homebrew/bin/blender`), installed Dec 1.
- uv venv `~/.video-pipeline/venvs/char3d` (Python 3.11): gradio_client 2.7, trimesh, pillow, numpy.
- Bridge: HTTP jobs on `/muse-bridge/accounts/chatgpt` with the `X-Muse-Bridge-Token` header (the Claude bridge token
  from the muse-vps entry in `~/.claude.json`, read at run time). The MCP `codex` route has no shell, so it cannot
  fetch URL references ("NO_REFS No shell tool is available", Dec 1).
- Hugging Face: the HF MCP tool's `dynamic_space` only reaches MCP-enabled Spaces (TRELLIS.2 and Hunyuan3D-2.1 gave
  404); `gradio_client` reaches them directly. No HF token on the Mac (anonymous ZeroGPU quota).

## Results
(filled in below as each step finishes)
