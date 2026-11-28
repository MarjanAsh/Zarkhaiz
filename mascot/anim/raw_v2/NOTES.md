# raw_v2: new character, step 1 (Nov 28)

The user said the current character looks bad (face/mouth, arms/hands, stiff body) and asked for a NEW
character made with ChatGPT through the VPS bridge. Step 1 only: a new master + 4 test keys, for approval
before the full set. No video, no paid tools.

## Files
- `new_master.png` (1024x1536): relaxed stance, weight on one leg, arms softly bent, hands loosely closed near
  the thighs, closed-mouth smile, looking at camera. Chosen from two candidates.
- `alt_master_b.png`: the other candidate (more photographic, bigger in frame, flatter stance). Kept in case the
  user prefers it; keys would then have to be redone from it.
- `present_end.png`, `explain_end.png`, `pointcam_end.png`, `thumbs_end.png`: edits of `new_master.png`.
- `sheet.jpg`: contact sheet (master + 4 keys).
- `make_v2.py`: the generator (`master` / `key <present|explain|pointcam|thumbs>`), prompts inside.
- `refs/source.png`: `mascot/rig/source.webp` converted to PNG for the bridge.

## Route used
- `GET /muse-bridge/accounts/chatgpt/health` -> `{"login": "Logged in using ChatGPT", "provider": "chatgpt-codex"}`,
  no `"images": true`. There is no `/accounts/codex` HTTP path.
- The MCP route list shows a `codex` route (reference_capable, PNG/JPEG), but it takes references and returns
  assets as base64 through the agent's own context (MB-sized images): not used.
- Tested: a job on `/accounts/chatgpt/jobs` with an `images` or `references` field -> Codex reported "no image
  files received". So uploads do NOT reach the HTTP jobs route.
- Used: HTTP jobs on `/accounts/chatgpt` with the references as raw.githubusercontent.com URLs of this branch;
  Codex downloads them and its reply must contain each file's sha256 (checked by `make_v2.py`, all matched).
  References: `mascot/anim/raw/master.png`, `raw_v2/refs/source.png`, `mascot/character/refs/sheet1.jpg`
  (+ `new_master.png` as the edit base for the keys).

## Tries and checks
- Master: 2 jobs in parallel (81120bf8..., 9456f86f...), both fine; picked the first.
- Keys: 1 try each, all passed (jobs 720bdc78 present, f45967fc explain, 80db538e pointcam, cb909111 thumbs).
- Check vs new_master (mean abs grey difference, 0-255): head 3.1-3.6, legs 1.5-1.9; figure top 89-90 px and
  feet 1471-1473 px in all, so same scale and position. Hands zoomed: five clear fingers, no blur.

## Problems / open
- The new man has realistic proportions; the old master was chibi-like (big head). Face, glasses, beard, hair,
  suit and pocket square match. If the user wants the old big-head proportion, say so before the full set.
- Edits are not truly pixel-identical (small regeneration noise on the face, ~3 grey levels): fine for
  in-betweens, but the head should still come from one master (LivePortrait) in the animation.
- A watch appeared on his left wrist (not in the old master); it is consistent across all five images.
- Next (after approval): the full key set (quarter-way keys etc.) from `new_master.png`, as in `mascot/anim/README.md`.
