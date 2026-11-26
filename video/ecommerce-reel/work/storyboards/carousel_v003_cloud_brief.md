# Cloud brief: 6 carousel scenes for preview v003 (2026-11-27)

Start a new **cloud** session in the **Zarkhaiz** environment (repo MarjanAsh/Zarkhaiz, branch `ccr-e371ce1b-168zzm`)
and paste everything below the line as its first message.

---

Background: I'm editing a ~90 s Urdu talking-head Instagram reel of myself giving e-commerce advice (patience; no
agency has a magic lamp; follow a process). The edit is done locally on my Mac: cut EDL v003 (89.9 s), bright pro-camera
grade, 86 Roman Urdu caption groups. The 6 carousel B-roll cards are still missing. I want them made on the ChatGPT
bridge, in a look like the Neonbox Studios Instagram carousel: warm studio, tungsten lamp, mood-board wall. A lime
italic serif headline and a "0X / Step" label are added later in HyperFrames, NOT in the images. My face stays local, so
the scenes have NO person; a local cut-out of me goes on top. The bridge refuses my Mac (401). An earlier cloud session
in the "AI Tools" environment was refused too, because its token only covers /muse-bridge/. Repo rules (CLAUDE.md):
never commit keys, version outputs, report honestly what was and wasn't checked.

TASK: Make 6 background scene images for the reel's carousel cards using ONLY the ChatGPT image bridge
(https://zarkhaiz.duckdns.org, the same bridge `mascot/library/tools/gen.py` uses in `run_bridge`). Push them to a new
branch `claude/ecom-carousel-v003`. The reel folder `video/ecommerce-reel/` is not on any pushed branch, so create only
the new folder below.

Step 0, check the bridge first: `curl -s -m 30 https://zarkhaiz.duckdns.org/health`. If it answers 401/unauthorized, stop
and tell me that this environment's proxy doesn't add the bridge token for /health and /jobs. Do not fall back to
Gemini, OpenAI, Hugging Face or Muse.

How to call it: write a small script `video/ecommerce-reel/assets/broll/carousel_v003/gen_scenes.py` that copies
`run_bridge`'s flow in text-only mode, without reference images:
1. POST {BRIDGE}/jobs with {"prompt": ...}.
2. Poll {BRIDGE}/jobs/{id} every 10 s until it is done or failed (25 min timeout).
3. Download the last image file from {BRIDGE}/jobs/{id}/files/<name>.

Never put the bridge token in any file; the proxy adds it. If a reply mentions "usage limit", stop and report how many
images were done.

Shared style (add to every prompt): photorealistic editorial photo, vertical portrait 1024x1536. A warm, cosy creative
studio office: tungsten desk lamp, a mood-board wall with pinned photos and swatches behind, warm wood and charcoal
tones, shallow depth of field, cinematic. Warm and well lit, NOT dark or murky (the cut-out placed on it comes from
bright footage). NO people, no hands, no faces, no mannequins. No words or logos anywhere except where a scene asks
for screen text. Composition: keep the top third calm and plain (a headline goes there). Keep the bottom-centre area
free of props (a chest-up cut-out stands there, about 60% of the width). Put the props in the middle band, to the left
and right.

The 6 scenes (in `video/ecommerce-reel/assets/broll/carousel_v003/`):
1. `scene01_hook.png`: an open laptop on the desk, its screen showing a clean minimal online-store dashboard that
   clearly reads "0 orders". A cold untouched cup of chai and a phone face-up with an empty notification screen.
2. `scene02_shop_vs_store.png`: left side, a closed metal roller shutter of a small Pakistani bazaar shop, seen through
   the studio window or as a framed photo on the wall. Right side, a laptop on the desk showing a bright online store
   product grid. The contrast between the two is clear.
3. `scene03_sabr.png`: a calm, tidy desk with a brass hourglass with sand running, a small plant, a closed notebook and
   a pen. A peaceful mood.
4. `scene04_process.png`: a paper wall calendar on the mood-board wall with many days crossed off in red marker.
   Sticky notes in a row showing a step-by-step process, without readable words.
5. `scene05_no_magic.png`: an antique brass "Aladdin" oil lamp on the desk under the desk lamp's spotlight, a thin
   wisp of smoke, slightly ironic.
6. `scene06_end.png`: a tidy desk with a laptop showing an online store with a product grid and a small "New order"
   notification. A warm, hopeful, end-of-day light.

Open and check every image yourself. Redo a scene once if it shows a person or hands, misspelled or extra text, a
cluttered top third, or props covering the bottom centre. If the redo is still flawed, keep the better one and note the
flaw.

Deliver:
- `prompts.json` in that folder: each final prompt, the bridge job id, the try number and any noted flaw. No account
  names or emails.
- A short `README.md` in that folder: what the images are for (B-roll cards for preview v003 of the e-commerce advice
  reel; a cut-out and a lime italic headline are added later on the Mac), how they were made, and any open flaws.
- Commit only that folder on the branch `claude/ecom-carousel-v003` and push it
  (`git push -u origin claude/ecom-carousel-v003`). I approve pushing these 6 generated images (no footage, no face) to
  the public repo.
- Do NOT open a pull request; my local reel session pulls the branch itself.
- Finish with a short report: which images are done, the branch name, and any flaws.
