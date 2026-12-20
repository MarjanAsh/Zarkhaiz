# Zarkhaiz / OutputDM: notes for every Claude session

## Rule 1 (the user's first and fixed rule, 2026-11-14): look at everything installed before working
Before any work in a session, and again before each new kind of task:
1. Look through the user's **skills, plugins and connectors** first (the skills list in the system prompt,
   `ListSkills` / `ListPlugins` / `ListConnectors` where available), including the user's own customised ones.
2. Then look at the **MCP servers and their tools** (the deferred tools list, `ToolSearch`).
3. Pick the ones that fit the task and use them smartly. Start with `anthropic-skills:task-observer` (its own rule:
   before the first tool call of a session). For video work this means at least `video-pipeline-doctor` (new
   container), `animate` / `choreograph` (motion), `media-use` (cutouts, images, audio) and `video-export-qa`
   (after every render, before delivering).
4. Only then do the work. In the reply, say which skills, plugins, connectors and MCP tools were used and why
   any obvious one was skipped.
Why: in the 2026-11-13 session none of the user's 100+ installed skills were used, the work took the expensive
route (the v012 choppy reel), and the user's credits ran out.

Read this first, then `video/README.md` (the reel, its version history and how to rebuild it)
and `mascot/README.md` (the character images).

## Where the work is
- Branch: `ccr-e371ce1b-168zzm`. On 2026-11-24 the v020 branch `claude/vibrant-shannon-i2w0rk` was merged into it, so all work (v020 and the 360 turn) is here. Continue on it unless the user names another branch.
- Current reel: `video/outputdm-reel/out/outputdm_founder_reel_v021.mp4` (v021, Nov 26: natural arms: relaxed stance,
  quarter-way keys, calm-arms pass in director.py, spring timing, rigid hands by `mascot/anim/tools/fix_hands.py`;
  read `mascot/anim/README.md`, v021; rebuild order gen_keys -> build_anim -> fix_hands -> copy to the reel). Built on v020 (1080x1920, 60 fps, 48 kHz): the acting
  system (read `mascot/anim/README.md`, section v020, and `mascot/anim/manifest.json`): lip-sync generated from the
  voice, 29 expression presets, 22 arm poses, calm head acting, all chosen by `mascot/anim/tools/director.py` from
  the script and the real word times (`acting.json`). QA in `video/outputdm-reel/qa/v021/qa.md`. v020 to v012 kept.
- New character v2 (2026-11-28, the user approved it): `mascot/anim/raw_v2/` (new_master + 46 keys made with ChatGPT through
  the bridge, read `mascot/anim/README.md`, "v2 character"). Wired in with ANIM_SET=v2; current: Ad 03 v004 (`video/outputdm-ad03/out/outputdm_ad03_v004.mp4`, hands and head fixed; for v2 run `fix_hands.py --all`).
- Next character (2026-11-29, the user: v2 "bht shit hai", wants a 3D cartoon that really moves, FREE tools only;
  OpenRouter stays free tier, Wan 3.0 is paid/closed): Wan 2.2 on Kaggle's free GPU, notebook `video/kaggle-wan22/` (README there).
- Real 3D model of the v2 character (Dec 1, the user's choice): `mascot/model3d/` (read its README). Best model:
  `mascot/model3d/mesh/h3d21_front_b_v002/textured_mesh.glb` (Hunyuan3D-2.1 on Modal), stills in `stills/`; waits
  for the user's approval. Mitten hands and a soft face are the known limits.
  On the Mac: Blender 5.3 (Homebrew), uv venv `~/.video-pipeline/venvs/char3d` (gradio_client, trimesh).
- Rebuild brief (Dec 1, the user): likeness first, ONE rigged model, originals (`mascot/rig/source.webp`,
  `mascot/character/refs/`, `mascot/office-v2/`) are the source of truth for face and proportions, not the v2
  master. Step 2 is built: rigged character v3_002 in `mascot/model3d/rig/` (MPFB in Blender on the Mac; sheet
  `rig/sheet/character_sheet_v002.jpg`; rebuild `zsh mascot/model3d/rig/make.sh`). REJECTED by the user on Dec 1 (see README, "User.s verdict"); wait for his new direction
  before step 3 (face test). If git or python3 fail with an Xcode licence message, prefix commands with
  `export DEVELOPER_DIR=/Library/Developer/CommandLineTools`.
- Current direction (Dec 1, the user): the ORIGINAL mascot look, moving, made with Muse image-to-video through the
  muse-vps connector; the rigged MakeHuman model `mascot/model3d/rig/` was REJECTED ("ye to wo hai hi nahi"), do not
  animate or polish it. Read `video/muse-i2v/README.md` (what Muse can and cannot do, the two test clips).
  Founder reel in this look: `video/outputdm-reel-muse/` (storyboard_v001.md is the log; preview
  `out/outputdm_founder_reel_muse_preview_v003.mp4`, waiting for the user's review). Pipeline: start frame =
  the ORIGINAL mascot composed on an empty office plate -> Muse image-to-video -> LatentSync on Modal
  (branch `modal-lipsync`) -> `assemble.py`.
- GPU work: Modal through GitHub Actions (repo secrets MODAL_TOKEN_ID / MODAL_TOKEN_SECRET, payment card on the
  account; the user, Dec 1: "modal to connect kia tha ... github repo pe bhi attach hai"). Not on the Mac or the VPS
  (VPS: 4 CPU, 7 GB RAM, no GPU). The gh token has no `workflow` scope, so new GPU jobs reuse `wan22-modal.yml` on
  their own branch (`gh workflow run wan22-modal.yml --ref <branch>`, `modal/wan_clips.py` = the job script).
  Before saying a service is missing, check `gh secret list` and the remote branches, not only this machine.
- Ad 01 (2026-11-26, viral ad with the user's nine-beat script, also for paid ads): `video/outputdm-ad01/` (make.sh,
  AD_COPY.md, `video/README.md` "Ad 01"). Same character pipeline with REEL_DIR / ANIM_TAG=ad01.
- Ad 02 (followers) `video/outputdm-ad02/`, Ad 03 (website, Nov 27) `video/outputdm-ad03/`. For the next
  ad copy this folder, write lines.json and the nine scenes in main.js, get the voice on the "AI Tools" environment, run make.sh.
- 360 + lip-sync test clip (2026-11-19): `video/turn360/` (HyperFrames project, 5.3 s, 1080x1920, 60 fps), character
  from `mascot/turn/` (read its README: library angles + FILM turnaround, voice-driven mouth shapes, limits). The user's
  reference reels were Seedance 2.5 (Dreamina / ArtCraft) and Gemini (Veo) videos, not Claude; a ready Dreamina prompt is
  `video/turn360/seedance_prompt.json`. Next step for a slow clean 360: 16 body angles through the bridge.
- Skill observations (task-observer): `skill-observations/` at the repo root; run its session-start scan with that path. v010 (puppet rig), v009 (pose images, also 4K) and the v011 library showcase kept.
  `outputdm_founder_reel_v009_4k.mp4` (2160x3840), 39 s, Roman Urdu captions, Urdu voiceover.
- Character: from v015 `mascot/anim/` (read its README: one master body, bridge edits as keys, FILM in-betweens,
  mouth patches). v012-v014 used `mascot/library/` bodies + head swap (choppy: do not go back to swapping whole images). Before: puppet rig `mascot/rig/RIG.md` (v010),
  the 17 pose images `mascot/character/CHARACTER.md` (v009).
- Mascot asset library v1 (the user's direction from 2026-11-13: build reusable assets, no rendering for now):
  `mascot/library/` (117 assets, `library.json`, contact sheets in `sheets/`), read `mascot/library/README.md`.

- Talking-head page content (Dec 13, the user's new direction for the OutputDM page: casual, unscripted talking
  heads he records himself, entertainment + business, one every alternate day; Claude edits and writes the posting
  guide, he posts): `video/talking-head-01/` (README, POSTING.md, `build.py`). Current: `out/th01_uncle_v002.mp4`
  (post first), `out/th02_bhatija_v002.mp4` (2 days later). Keep the edits light so they stay organic.
  Talking-head 03 (Dec 17, the user asked for a HIGH-END edit: every pause, filler and retake cut, motion graphics,
  swishes, music): `video/talking-head-03/` (README = pipeline), current `out/th03_followup_v006.mp4` (Dec 18, full script, no crop, original frame with a very light grade, no cutout, animated card fillers; v003 was
  restyled to his reference reel instagram.com/share/DzHP4t17h: presenter cut out on an off-white background, big
  lowercase key word behind the head, white UI cards, blur transitions; README "v003" has the style breakdown and
  the build order cues3.py -> render3.js -> compose3.py). v006 APPROVED by the user on Dec 18; he posts it. Instagram links: yt-dlp from the
  cloud works only sometimes (HTTP 429 / login wall); retry later or ask for the file.

## The user's standing rules for the reel
- Plan first (the user's request, Nov 15): before building or rendering anything, tell the user in chat what you
  will do and wait for the go-ahead. Show cheap test stills before any long render. The character is being finalised
  for a series of videos, so it must be right before more reels are made.
- Proportions and angles (v019, the user's choices): head at 93 % (`HEAD_S` in `main.js`); the body turns only
  SLIGHTLY toward the content cards (frame 2 of 5 of the front -> 3/4 move, never the full 3/4); the body stays as
  drawn in the library (no narrowing). In v020 body turns are OFF (`director.py`, `turns=False`): the user
  found the first v020 render broken and not symmetric.
- Character: the mascot library from v012 (rig in v010, 17 poses before). Never the angry pose. Face (v017, the user
  asked for a new face by any means): the whole head is animated from the ONE master image with LivePortrait; never
  paste mouth or face patches again (they read as stickers). v018 had no talking mouth; from v020 (the user's request,
  Nov 16) he talks: the mouth is generated from the voice (`audio_motion.py`). The per-letter mouth shapes of
  `visemes.py` were rejected ("not good at all"): never use them.
- Not a sticker (v018): the character must sit in the scene: lit for the stage (rim light, dark legs, reflection),
  no rigid tilt or card-like turn of the whole cutout; body motion is a soft bend with planted feet.
- The character moves with the spoken words (pose and position changes on words), not just fading in.
- Motion graphics are big and bold.
- Line 3 must say "kaam kar rahe hain".
- No blinking: check every frame's brightness for single-frame dips before delivering a render.
- Smooth character (v015): never swap whole body or head images. Poses are edits of ONE master, arms move through
  in-between frames. No mouth or eyes-to-chin face patches (they read as a face inside the face); every frame's cutout edge is cleaned by `mascot/anim/tools/edges.py`.
- Ultra smooth (v013): one character for the whole reel, poses held >= 1.5 s with 0.4 s dissolves, no sound on
  character movements (the swish annoyed the user), render at 60 fps.

- Symmetric and whole (the user's review of v020, Nov 16: "shoulders and face break, not symmetric, cuts"): no warp
  of the body cutout for shoulders or leaning, no head tilt or roll, head within 3.5 degrees, no one-brow accents, and
  every saved cutout goes through `edges.clean()`. Zoom into stills at shoulders, outline and neck before sending.
- Acting (v020): do not hand-write arm storyboards in `main.js`. Change the script, `staging.json` or the director's
  rules, run `director.py`, and read its log. A pose that would leave the frame is never used.
- Paid tools (Nov 16): no paid video generation at all. Kie (the user's kie-ai skill) and Higgsfield may be used for
  IMAGES only; state the cost and get a yes before a batch; never write the Kie key into the repo.

## Tools (not in the repo, install in a new session)
- Render toolkit lemo-opuscar: clone https://github.com/lemomo-ai/lemo-opuscar to
  `/home/user/lemomo-ai/lemo-opuscar`, `npm install`, a `.venv` from `requirements.txt`.
  For 4K, its `core/render/page.mjs` needs `deviceScaleFactor: +process.env.LEMO_DSF || 1`
  (see `video/README.md`, Rebuild).
- Character animation build: `pip install torch torchvision` (PyPI), `opencv-python-headless`, and the FILM model in
  `/home/user/models/` (from `https://huggingface.co/jkawamoto/frame-interpolation-pytorch/resolve/main/film_net_fp32.pt`;
  commands in `mascot/anim/README.md`).
- Head animation: LivePortrait in `/home/user/LivePortrait` + weights (commands in `mascot/anim/README.md`, Head).
  The `AI Video Editor` environment allows the Hugging Face hosts; it does not reach the ChatGPT bridge (that is on `zarkhaiz`).
- Lip-sync and word times (v020): JoyVASA in `/home/user/JoyVASA` + weights, `torchaudio`, `transformers`, `einops`
  (commands in `mascot/anim/README.md`, "Install (v020 additions)"). Free, CPU.
- Gemini TTS: the Google AI Studio key is a network secret on the `zarkhaiz` and `AI Tools` environments (header
  `x-goog-api-key`); pass any dummy file as `GEMINI_KEY_FILE`, the proxy adds the real key. Image generation
  needs billing on that key (free tier limit is 0). Never commit keys.
- Image generation for the mascot library: `mascot/library/tools/gen.py` falls back automatically
  gemini → openai → ChatGPT bridge (zarkhaiz.duckdns.org, token injected by the proxy). Status is in `mascot/library/README.md`;
  the bridge upgrade for the VPS (given to ChatGPT there by the user) is `mascot/library/bridge/GPT_INSTRUCTIONS.md`.

## Keep the hand-off current (required)
The user moves between sessions and Claude accounts; the chat does not travel, only this repo does.
After every change you make:
1. Update `video/README.md` (or `mascot/README.md`): a new version section saying what changed, why,
   and what is still open. Update the "Final files" line when the output changes.
2. Update this file if the branch, the current files, the rules or the tools change.
3. Commit and push, with the README update in the same push as the work.
Write any decision the user made in chat into the README, so the next session knows it.
