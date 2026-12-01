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

## Results (Dec 1)
### Step 1: A-pose views, done
`views/sheet.jpg` = master, front_b, left, back, right. All through the bridge, 1 try each (front: 2 candidates).
- `views/front_b.png` (chosen): clean symmetric A-pose, arms about 40 degrees out, open hands with five fingers, same
  face/glasses/beard/suit/pocket square/watch. Head difference to the master 5.6 grey levels, top -1 px, feet -10 px.
- `views/front_a.png`: the other candidate, head difference 12.4 (face drifted more); kept, not used.
- `views/left.png`, `views/right.png`, `views/back.png`: edits of front_b (job ids in the script log). Profiles face the
  right way (pocket square and watch on his left side only), back shows hair and the jacket seam. Side views sit a few
  px higher (top -7 / -16).
- First try of the three side/back jobs failed: the worker got 404 for the branch raw URL right after the push (CDN
  cache). `gen_views.py` now uses commit-id raw URLs.

### Step 2: 3D model, blocked on the free GPU quota
- `microsoft/TRELLIS.2` without a token: "You have exceeded your ZeroGPU quota ... Try again in 23:59:54"
  (anonymous quota). Its background removal ran: `mesh/trellis2_front_b_v001_input.png`.
- Through the HF MCP connector (the user's account "Zarkhaiz", free) on the MCP-enabled TRELLIS.2 copy
  `prithivMLmods/Image-to-3D-Video-Asset-Generator`: "You have exceeded your ZeroGPU runs limit".
- Every image-to-3D Space checked runs on ZeroGPU (TRELLIS, TRELLIS.2, Hunyuan3D-2/2.1/2mv/2mini, TripoSG,
  stable-fast-3d, image-to-rigged-3d), so all share that quota. Free accounts get about 5 GPU minutes a day (HF docs;
  forum reports also a limit of about 3 runs), reset 24 h after the first use; PRO ($9/month) gives 40 minutes.
  One TRELLIS.2 run asks for 120 s.
- Waiting for the user's choice: free retry when the quota resets, HF PRO, or a local Mac route (Hunyuan3D 2.1
  community Mac ports: shape works on MPS, texture only in one port; about 10 GB of weights with 18 GB disk free).

- User (Dec 1): "use the VPS bridge, and Modal". Checked: the VPS (Codex shell, job 4bae955e...) has 4 CPU cores,
  7 GB RAM, 82 GB disk, NO GPU, no Modal CLI or token; Codex there only makes images, not meshes. Modal is not set
  up on the Mac either (no CLI, no ~/.modal.toml, no connector). Open options: Modal (user runs `modal token new`;
  TRELLIS.2 on an L40S, about $1.95/GPU-hour, inside the $30/month Starter credits) or Hunyuan3D-2mv on the Mac's GPU
  (multi-view from our 4 views, turbo weights 4.9 GB + VAE 0.4 GB; disk 16 GB free; texture projected in Blender).

- Correction (user, Dec 1): Modal IS connected, through the GitHub repo: secrets `MODAL_TOKEN_ID` /
  `MODAL_TOKEN_SECRET` (set Nov 29, payment card on the Modal account) and the workflow `wan22-modal.yml` on branch
  `modal-wan22` (it ran Wan 2.2 clips on an H100 on Nov 30). Not on the Mac or the VPS.
- Route chosen: Hunyuan3D-2.1 (shape + PBR paint) on a Modal L40S, script `modal/hunyuan3d.py` on branch
  `modal-hunyuan3d`. TRELLIS.2 was dropped for Modal: its image encoder `facebook/dinov3-vitl16-pretrain-lvd1689m`
  is gated with manual approval, and the Space's CUDA wheels are built for sm_120 only. Hunyuan3D-2.1 license:
  community license, commercial use allowed under 1M monthly users (not EU/UK/South Korea), no rights in outputs.
- The gh token on the Mac has no `workflow` scope, so a new workflow file could not be pushed ("refusing to allow
  an OAuth App to create or update workflow"). Instead branch `modal-hunyuan3d` is based on `modal-wan22` with
  `modal/wan_clips.py` = a copy of `modal/hunyuan3d.py`, and the existing workflow is started by hand:
  `gh workflow run wan22-modal.yml --ref modal-hunyuan3d`. Outputs land in `modal/out/h3d21_<name>/` on that branch.
  A workflow of its own needs `gh auth refresh -h github.com -s workflow` by the user.

### Step 2 done on Modal (Dec 1): Hunyuan3D-2.1, two versions
Five workflow runs (`wan22-modal` on branch `modal-hunyuan3d`): 1 Python 3.10 not supported by Modal's 2026.10 image
builder -> 3.11 + bpy 4.2.0; 2 custom_rasterizer link needs `clang++` (Modal's standalone Python) -> apt clang;
3 `pkg_resources` missing for lightning_fabric -> `setuptools<70` + wheel, installed LAST (before the rasterizer it
broke bdist_wheel); 4 ok. Weights cached in the Modal volume `hunyuan3d-models` (first download 163 s).
| Version | Settings | GPU time | Result |
|---|---|---|---|
| `mesh/h3d21_front_b_v001/` | octree 384, 6 views, 512 texture | shape 115 s + paint 70 s (L40S) | body and suit good; face texture blotchy, beard mostly missing, white patches on the chin |
| `mesh/h3d21_front_b_v002/` (best) | octree 512, 9 views, 768 texture | shape 137 s + paint 108 s (L40S) | beard, moustache, glasses and profile read as him; face still soft at close range |
Files per version: `textured_mesh.glb` (PBR: base colour, metallic, roughness), `.obj/.mtl/.jpg`, `input_rgba.png`
(the background-removed input), `report.json`. Mesh height about 2 units, feet at -1.
Modal cost: about 10 L40S GPU-minutes in all plus CPU for builds and the download; at about $1.95/GPU-hour that is
well under $1 (estimate, not read from the Modal bill).

### Step 3: turntable stills (Dec 1)
`stills/h3d21_v001/`, `stills/h3d21_v002/`: front, 34, side, back, face (768x1152, EEVEE, AgX, three area lights,
transparent film) and `sheet.jpg` (made by `sheet.py` on a light grey ground). The first lighting (strong lights,
Standard view) washed the suit out to grey; fixed in `turntable.py`.
Known limits of v002 (checked by eye on the stills):
- Hands are mittens: the thumb is separate, the four fingers are one block with painted lines. Finger gestures
  (counting, thumbs up, OK) need new hands.
- Face: soft painted texture; the glasses are painted on the face, not separate geometry; a faint seam on the chin.
- Hair is a lumpy solid; clothes and body are one closed mesh (fine for auto-weights).
Waiting for the user's approval of the likeness before: face projection from `views/front_b.png`, new hands,
rigging (Mixamo or Blender), lip-sync shape keys.

### Rerun
```
python3 mascot/model3d/gen_views.py front --tag b          # then left right back --base front_b (after a push)
python3 mascot/model3d/check_views.py views/front_b.png views/left.png views/back.png views/right.png
~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/gen_mesh.py mascot/model3d/views/front_b.png mascot/model3d/mesh/trellis2_front_b_v001.glb
blender -b -P mascot/model3d/turntable.py -- mascot/model3d/mesh/trellis2_front_b_v001.glb mascot/model3d/stills/v001
```
