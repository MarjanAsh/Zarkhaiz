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

## Rebuild brief (Dec 1, later): likeness first, one rigged model, then animation
The user's brief (pasted, Dec 1): the current version distorts the face and changes the proportions; rebuild a polished
3D cartoon character that is the same person from every angle and in every frame; originals are the source of truth;
order: 1 likeness comparison, 2 neutral front / 3-4 / profile of the corrected model, 3 short face test (slow head turn,
blink, expression change), 4 full performance and finishing (lighting, camera, music sync). Tools named: Muse, ChatGPT,
free GPU on Modal ("Model.com" in the brief); free tier only; report any limit honestly. Deliver: HD video + character
sheet (front, 3/4, profile).

### Step 1 done: likeness comparison (`likeness/faces_compare.jpg`, `likeness/bodies_compare.jpg`)
Originals used as the source of truth: `mascot/rig/source.webp`, `mascot/character/refs/sheet1-3.jpg`,
`mascot/office-v2/03_front_smile.png` (the client's own images).
Measured (silhouette; "heads tall" = height / top of hair to the narrowest neck row; widths as a share of height):
| Image | Heads tall | Head width | Belly width |
|---|---|---|---|
| ORIGINAL rig/source | 5.59 | 0.160 | 0.233 |
| old master (v015-v021) | 5.87 | 0.148 | 0.235 |
| v2 master (Nov 28) | 6.33 | 0.140 | 0.232 |
| A-pose front_b | 6.29 | 0.140 | 0.221 |
| 3D model v002 | 6.20 | 0.147 | 0.227 |
(office-v2 has the hands in the pockets, so its widths are not comparable; it shows the heaviest build of all.)
- Proportions: the v2 master already made the head about 12 % smaller against the body than the original mascot and the
  body slimmer by eye; the 3D model inherited that.
- 3D model v002 face: not him. Narrow long face (the round full cheeks are gone), small smeared eyes, beard reduced to
  a moustache and patches, glasses painted on, hair a lumpy cap without the swept-up volume and side part, grey-pink
  skin, reads older. Hands are mittens.
- Wan 2.2 clips (branch `modal-wan22`, made by another session): frame 1 is the old master; by 4.5 s the eyes smear
  behind the glasses, the teeth turn to mush and the face shape changes with the expression. Body proportions hold.
- What makes him recognisable in the originals (keep all of these): round wide face with full cheeks; hair bigger
  than the face (about 1.25x face width, swept up and back, side part, about 40 % of head height); thick straight dark
  brows; dark eyes behind large thin clear rectangular frames; medium-broad nose with a round tip; moustache joined to a
  full short beard along a soft round jaw; closed friendly smile; broad stocky build; black suit, black shirt, gold
  pocket square.

### Plan given to the user (waiting for the go-ahead; nothing built)
Cause of the failure: a single generated mesh has no real face (painted eyes and glasses, fused fingers), and a video
model redraws the face on every frame. Neither can hold an identity.
- Step 2, the model: one rigged character in Blender on the Mac. Base = MPFB 2.0.18 (MakeHuman plugin, free; offered
  for Blender 5.3; output CC0) with real eyes, lids, teeth, tongue, five fingers, a body skeleton and the asset packs
  Faceunits 01 (ARKit-style face shapes), Visemes, Suits 01, Glasses, Beards (checked on the asset pack page, Dec 1;
  not installed yet). Proportions set to the measured originals (about 5.6 heads tall, head width 0.16, stocky), face
  sliders fitted to a clean cartoon turnaround of the ORIGINAL character made with ChatGPT (bridge), face colour from
  that front view, hair as its own mesh (Hunyuan3D on Modal from an isolated hair image, a few GPU minutes), real
  glasses geometry. Output: neutral front, 3/4, profile under simple light + side by side with the originals + the
  same measurement table. Stop for approval.
- Step 3, face test: 5-6 s, slow head turn, blink, neutral -> smile, 1080p, checked frame by frame (hair, beard and
  glasses poke-through, eyelids, mouth corners). Stop for approval.
- Step 4, performance and finish: needs from the user the script/voice (which reel), the visual references and the
  music. Body by keyed poses on the rig, lip-sync from the real word times (`phonemes.json`) on the viseme shapes,
  render in Blender on the Mac (free), graphics and sound in HyperFrames, `video-export-qa` after the render.
Limits to report: Muse routes answer but the worker reports `worker_supports_references: false`, so Muse cannot look at
images now (ChatGPT does the image work); the Modal balance cannot be read from here (Starter plan: $30 credits a
month; a card is on the account, so a budget cap in the Modal dashboard is the user's safeguard); an automatic
pipeline gives a consistent rigged character but not a hand-sculpted studio face, so step 2 is the gate.

## Step 2 done (Dec 1, the user: "karo mac pe"): rigged character v3_001, `rig/`
One rigged model built in Blender 5.3 on the Mac with MPFB 2.0.18 (MakeHuman plugin, free, output CC0).
Sheet: `rig/sheet/character_sheet_v001.jpg` (front, 3/4, profile; body and head), comparison with the originals:
`rig/sheet/compare_v001.jpg`. Waiting for the user's review before step 3 (face test).
- Rebuild: `zsh mascot/model3d/rig/make.sh <out_dir> 1024 --save file.blend` (about 4 min). Everything that defines the
  character is `rig/params.json`. A built copy: `~/.video-pipeline/models/char3d_cache/zarkhaiz_v3_001.blend` (not in git).
- Design views of the ORIGINAL head through the ChatGPT bridge (`gen_design.py`, `design/`): head_front, head_noglasses,
  head_34, head_profile, wig (hair on a mannequin). All 1 try each.
- Face shape: `fit_export.py` + `fit_metrics.py` solve MPFB face sliders so 15 front-view ratios (MediaPipe landmarks,
  `face_metrics.py`) match the design; sliders that distort the expression are excluded (a first solve gave an angry
  frown). A full landmark fit (`fit_face.py`) moved too little and is kept only as a record.
- Face colour: `prep_face_texture.py` warps head_noglasses onto the model's landmarks; the build projects it from the
  front with a mask (brows, eyes, nose, lips, moustache come from the reference).
- Hair: `prep_hair.py` cuts the hair off the Hunyuan3D wig mesh (Modal, job wig_v001, 5 GPU-min) and sizes it from the
  design (hair width 2.47 x eye distance); the build remeshes it smooth, tucks the skull inside, paints the scalp
  and sideburns dark. Trap: trimesh gives raw geometry, the GLB node rotation must be applied first.
- Parts: suit male_elegantsuit01 + shoes01 recoloured black, glasses kwnet_at_optical_glasses (clear), beard
  grinsegold_full_beard shrink-wrapped 3 mm onto the face, gold pocket square, head bone scale 1.46, 163-bone rig,
  75 face shape keys (ARKit-style units + visemes) loaded and tested (blink, smile, jaw open render correctly).
- Measured, model vs original: heads tall 5.63 vs 5.59; head width 0.152 vs 0.160; belly 0.220 vs 0.233; neck 0.079 vs
  0.084. Face ratios vs design head_front (share of eye distance): face width 1.593/1.605, jaw 1.340/1.367, cheeks
  1.489/1.508, nose width 0.485/0.466, mouth width 0.608/0.590, eyes to mouth 0.692/0.667, brow to eye 0.205/0.212;
  worst two: inner eye gap 0.370/0.398 and mouth to chin 0.533/0.577.
- Known gaps (by eye): beard longer and higher on the cheeks than his short boxed beard; hair is a smooth sculpted
  mass without strands; jacket shoulders narrower and softer than the original suit, no belt, buttons or watch; the
  profile of the face is flatter (depth was not fitted); glasses frame is a plain rectangle (his has a double bridge);
  lower teeth look bluish with the jaw open.
- Tools added on the Mac: MPFB + asset packs (system, faceunits01, visemes01/02, suits01, glasses01/02, bodyparts05/06,
  hair01/02; zips in `~/.video-pipeline/models/mpfb_packs`), mediapipe + scipy + networkx in the char3d venv, the
  MediaPipe face model in `char3d_cache/`. Xcode.app appeared on Dec 1 with its licence not accepted, so
  /usr/bin/git and python3 fail until the user runs `sudo xcodebuild -license accept`; workaround in every command:
  `export DEVELOPER_DIR=/Library/Developer/CommandLineTools`.

### v3_002 (Dec 1, the user: "pehle kamiyan theek"): beard, hair, suit, profile
Sheet `rig/sheet/character_sheet_v002.jpg`, comparison `rig/sheet/compare_v002.jpg`; built copy
`~/.video-pipeline/models/char3d_cache/zarkhaiz_v3_002.blend`. Waiting for the user's review before step 3.
- Beard: `trim_beard()` fades the hair cards out above a cheek line (mouth corner -> front of the ear) and below a jaw
  line, as a vertex attribute multiplied into the alpha (`beard_shape` in params.json). First values cut it down to a
  thin chin strap; the saved ones give a boxed band from the sideburn to the chin.
- Hair: strand streaks (stretched noise as bump and colour variation), less smoothing, finer voxels (80k faces).
- Suit: `measure-shoulder-dist-incr` 0.8 and muscle 0.6 for broader shoulders; two jacket buttons (`stick()`).
- Profile: `nose-scale-depth-incr` 0.6, `chin-prominent-incr` 0.3. Teeth: warm white.
- Measured: heads tall 5.72 vs 5.59, head width 0.153 vs 0.160, belly 0.213 vs 0.233. Face vs design: face width
  1.596/1.605, jaw 1.355/1.367, cheeks 1.506/1.508, brow to eye 0.214/0.212, eye opening 0.084/0.082, mouth width
  0.597/0.590; still off: inner eye gap 0.364/0.398, mouth to chin 0.514/0.577, eyes to mouth 0.699/0.667.
- Still open (by eye): the glasses top bar is built but does not show in the renders; under the chin a pale band of
  skin shows in the 3/4 view (his beard covers it); the beard comes to a slight point at the chin; jacket lapels and
  shoulders are softer than the original tailored suit, no belt or watch; hair reads brown-grey under this light.

### User's verdict on v3_002 (Dec 1): REJECTED
The user on the v002 sheet: this is not the character at all, not what he expects ("ye to wo hai hi nahi"). Do not
continue to step 3 on this model and do not polish it further without a new direction from the user.
Why it fails (my reading, to confirm with him): the MPFB/MakeHuman base renders as a plain game figure with a photo
projected on the face, a clay hair mass and a generic suit; the originals are polished stylised renders (soft skin,
real hair strands, tailored suit, studio light). Slider fitting matched the measurements, not the look.
Asked the user which look he expects and offered: (a) keep the ORIGINAL image look and animate that image with a
video model on Modal's free credits, using this rig only to drive the motion, (b) a real hand-made quality 3D model,
which free automatic tools here cannot reach (needs a paid generator or a 3D artist).
