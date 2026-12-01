# Muse image-to-video: the original mascot look, moving (from Dec 1, 2026)

The user rejected the rigged MakeHuman model (`mascot/model3d/README.md`, "User's verdict") and said (Dec 1): he wants
the ORIGINAL mascot look, moving; use the Muse connector (ChatGPT/Codex and Muse are on it), check the skills list,
and use Blender properly, not as a workaround.

## What Muse can do (its own answer, task 7b4f8b35..., Dec 1)
- `media.generate_image` (text + local images) and `media.generate_video` (text + ONE still image as the first frame).
  No model name, duration, resolution or fps controls are exposed; no first+last frame; at most 1 video per task.
- NOT available: pose or driving-video input, video-to-video, audio input, lip-sync, 3D generation or rigging.
- Inputs: the bridge takes no uploads (`worker_supports_references: false`); put a public https URL in the prompt,
  Muse downloads it (commit-id raw GitHub URLs work; one transient 404 was retried by Muse). No credit cost is shown.
- Results: MP4 as a task asset. `muse_primary` files: `GET /muse-bridge/files/<id>`; `muse_secondary`:
  `/muse-bridge/accounts/muse-2/files/<id>`, both with the `X-Muse-Bridge-Token` header. Task state: `/muse-bridge/tasks/<id>`.
  The worker picks tasks up about every 2 minutes; a 5 s clip took about 1 minute.

## Tests (one try each)
| File | Start image | Result |
|---|---|---|
| `tests/face_test_v001.mp4` (muse_primary, 5 s, 960x960, 24 fps) | `mascot/model3d/design/head_front.png` | blink, head turn to the side and back, small smile. Same person in all 120 frames (MediaPipe finds the face in every frame; in the frontal frames face width, jaw and eye spacing stay within about 6-7 % of frame 1, which includes the smile). From frame 2 the hair turns blacker and glossier than the start image and the beard a little lighter. The turn went to about a profile, more than the 30 degrees asked. |
| `tests/body_test_v001.mp4` (muse_secondary, 5 s, 832x1040, 24 fps) | `mascot/anim/raw_v2/refs/source.png` (the original mascot) | arms down, weight shift, open-palm presenting gesture, nod. Head width stays 0.16 of the height (original 0.160), heads tall 5.5 -> 5.9 as he leans; hands keep five fingers; mouth opens slightly although a closed smile was asked. |
Frame strips: `tests/*_frames.jpg`. Waiting for the user's verdict on the look before anything longer is made.

## Open problems for a full reel on this route
- No lip-sync and no audio input on Muse: a speaking mouth has to come from another step (not solved yet).
- Clips are 5 s and each starts from one image: continuity between clips and identical framing need a fixed start
  frame per shot; identity is not guaranteed by the tool, so every clip needs the frame check above.
- Cost per clip is not visible from the worker; the user should check the Muse account's usage.

## Decisions and the lip-sync test (Dec 1, later)
The user approved the look of the two Muse tests ("Haan, yehi look") and chose: first video = the founder reel
(`video/outputdm-reel`, 9 lines, voice files in `vo/`), and a lip-sync test before deciding how the mouth moves.
- Base clip: `tests/talk_base_l02_v001.mp4` (Muse, head_front as first frame, mouth closed, greeting nod; 1 try).
- Lip-sync: LatentSync 1.6 (ByteDance, Apache-2.0) on a Modal L40S, script `modal/lipsync.py` on branch
  `modal-lipsync` (run like the Hunyuan job: `gh workflow run wan22-modal.yml --ref modal-lipsync`; inputs in
  `modal/in/`, jobs in `modal/lipsync_jobs.json`). First run: image build about 2 min, weights 44 s, the 5 s clip
  200 s of GPU (30 steps). Output 960x960, 25 fps (LatentSync's rate).
- Result: `tests/lipsync_l02_v001.mp4` = voice line 2 ("Assalam o Alaikum! Main Zarkhaiz, OutputDM ka founder.",
  starting at 0.7 s) on the base clip; frames in `tests/lipsync_l02_v001_frames.jpg`. The mouth opens and closes with the
  words and the face stays the same person; the mouth area is a little softer than the rest. Acting flaw of the BASE
  clip, not of the lip-sync: he bows deeply with closed eyes during the first words. Next base clips: eyes open, head
  within about 10 degrees while he speaks, bow only before or after the line.
- Not checked: lip-sync timing measured against the audio (judged by eye only); a full-body shot (small face).
Waiting for the user's verdict on the lip-sync before the nine shots of the reel are planned.
