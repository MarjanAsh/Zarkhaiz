# Talking-head 03: "Follow-up / 2 din baad reply" (Dec 17)

The user's recording (IMG_0273.mov, iPhone 4K HDR HLG, 78 s) following the script "client kehta hai ads chal rahe
hain, messages aa rahe hain, lekin sale nahi ho rahi… jawab 2 din baad… OutputDM.com". His brief: high-end edit like
reference reels (no separate reference file arrived, so the style is the usual premium talking-head look), EVERY pause
and filler and repetition removed, ultra smooth, music chosen creatively, soft swishes that keep people engaged.

Output: `out/th03_followup_v002.mp4` (43.1 s, 1080x1920, 30 fps, -14.5 LUFS). v001 kept.

## Pipeline (run in order)
1. tone-map: `ffmpeg -i IMG_0273.mov -vf "zscale=w=1080:h=1920,zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=6,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30" ... work/sdr.mov`
2. `python3 base.py`: cuts from `edl.json` (25 chunks between silences found at -38 dB / 0.12 s; three retakes of the
   opening line, "to… is liye", "sky's the limit", "bohat si companies" and stray fragments dropped), jump-zoom
   framing per chunk + 3 % slow push-in, voice clean-up (denoise, EQ, compressor) -> work/base.mp4, work/voice.wav.
3. `python3 cues.py`: captions (Roman Urdu, word-by-word highlight, CAPS = yellow), 13 graphics and 40 SFX placed
   on the output timeline -> work/cues.json.
4. `python3 sound.py`: synthesized lo-fi beat (90 BPM, A minor, ducked under the voice, stops before
   "Phuppo ka ghar?" and before "OutputDM.com") and SFX (whoosh, swish, pop, ding, error, boom, notification, riser).
5. `NODE_PATH=$(npm root -g) node render_overlay.js all`: overlay.html rendered frame by frame (Chromium) to
   transparent PNGs. Graphics: client checklist (ads ✓ messages ✓ sales ✗), AUDIT stamp, WhatsApp-style chat with
   "2 DIN BAAD" tag, PHUPPO KA GHAR? / EX? pops, CUSTOMER = IZZAT, SOLUTION, automation system card, reply-speed bars
   (competitors vs aap), OutputDM.com end card.
6. `python3 compose.py v00N` -> out/.
Raw and work files are not in git (365 MB source); the source is kept in the session upload only.

## QA v001
No pause over 0.2 s left in the voice, no black/freeze, no single-frame brightness dips, peak -1.3 dBFS.
Not verified by ear: music bed and SFX are synthesized and nobody has listened yet; caption words are timed by
syllable weight inside each chunk (not exact word times).

## v002 (Dec 18) after the user's review of v001
The user: "jo reference dia hai wesa to bilkul nahi hai", the beard looked like AI slop, "aaa" words must go, the
effect sounds were far too loud. Reference: https://www.instagram.com/share/DzHP4t17h (= reel Df85CkUvNoQ).
- Reference NOT seen: Instagram sends the link to its login page, so the style is still not matched. The user must
  upload the reel as a video file; then restyle captions, graphics and pacing to it. This is the open point.
- Beard: v001 was tone-mapped dark (hable) at 1080 and then zoomed up, so the beard became a blob. Now
  `work/sdr2.mov` = 1440x2560, `zscale npl=120` + `tonemap=mobius`, every zoom is a downscale, light unsharp.
- Fillers: flat sustained bands on spectrograms (ffmpeg showspectrumpic) = "aaa" or drawn-out endings. 12 removed
  (before "sales", "to aaa do din", "ne aaa messages", "lekin aaa reply", "ya aaap", "hai-ii respect", "jo aap aaa
  daily", "hai keee", "to-ooo unhon ne", "zyadaaa", "aaa automation", "aaa is tarah", "chahiye tooo", "aur").
  New cut list in `edl.json` (30 chunks). 51.6 s -> 43.1 s.
- Sound: all effects at 38 % of v001 (`SFX_GAIN` in cues.py), fewer swishes on cuts, music 0.42.
- QA: no pause over 0.2 s, no black/freeze; the three brightness steps the dip check reports are cuts / card
  entrances, not blinks. Not verified by ear.

## v003 (Dec 18): restyled to the user's reference reel
The reference was finally seen. `yt-dlp` could download reel Df85CkUvNoQ once (through the `watch` skill the user
named, github.com/mathiaschu/watch = yt-dlp + ffmpeg frames; the first try with bradautomates/claude-video got HTTP
429). Only 360x640 was served. The frames are not in the repo (someone else's video); this is what they show:

**Reference style (22 s, an editor's showreel for real-estate agents)**
- The presenter is CUT OUT and sits on a clean off-white background (#EEF1F4). No room, no bottom captions.
- Type: a thin small lowercase lead-in ("you're", "why do your", words arriving one by one out of a blur) and ONE
  huge bold lowercase key word with tight tracking ("selling", "videos", "attention"), placed BEHIND the head.
  Green gradient for good words, dark red for the problem word, pink-to-purple gradient once ("social").
  The key word arrives blurred with a coloured glow and sharpens in about 0.3 s.
- Photo cards fan out from behind the presenter. White rounded UI: pills with a small icon (appear one by one),
  a profile card with counting numbers, a message bar that types. Soft shadows, no emoji, no outlines.
- Camera: presenter scale and position change per section; every section change is a 3-4 frame full-frame blur.
- Two "zoom out into a device" shots (camera screen, phone in a hand). NOT copied in v003.

**How v003 does it** (files: `cues3.py`, `scene3.html`, `render3.js`, `compose3.py`; v001/v002 files untouched)
1. `edl.json`, `base.py`, `sound.py`, `cues.py` as before (v002 cut: no pauses, no fillers, natural beard).
2. Cutout: `npx hyperframes remove-background work/base.mp4 -o work/mat/fg.webm --device cpu --quality best`
   (media-use skill, u2net_human_seg, about 2 fps on CPU = 10-15 min for 43 s).
3. `python3 cues3.py` -> work/cues3.json: text beats made from the caption groups of edl.json (the CAPS word of a
   group is the big key word, words before it are the lead-in, words after it replace the lead-in), graphics,
   camera sections `[time, presenter scale, y of the hair line]`, SFX.
4. `NODE_PATH=$(npm root -g) node render3.js all` -> work/back/*.jpg (background, key words, cards that sit behind
   him) and work/front/*.png (white UI over the chest). `node render3.js 1.2 5.5` = cheap stills.
5. `python3 compose3.py v003`: back + cutout + front per frame (PIL), blur dip at section changes, then the audio mix.
- His clip is a close selfie (the reference is a full-body studio shot), so: cutout edges at the shoulders fade out,
  the hair line is pinned (585 px; 800 px in the two card sections where chat / reply-speed card sit above the head),
  small UI (pills, rating card, search bar) sits on the chest at y 1370-1560.
- Sound: same synthesized bed and effects as v002, quieter (SFX gain 0.34, music 0.36). The `earshot` tool the user
  has as a skill could not be installed in the cloud session (pip from GitHub was refused), so no new sounds.
- Matte clean-up in `compose3.py` (`person()`): saturated purple pixels removed (the monitor behind him), an opening
  removes thin strips, and in frames where the raw matte touches the left frame edge beside the head the outline is
  smoothed (around 17.4 s the monitor's top edge was kept). The rank filters make the compose slow: about 30 min.
- QA v003: 1080x1920, 30 fps, 43.07 s, full decode clean, -14.5 LUFS, peak -1.5 dBFS, no black or frozen frames, no
  single-frame brightness dips; one frame per second viewed on a sheet (text, cards, hands, head outline).
  Not verified: nobody has LISTENED to the mix; the text words are timed by syllable weight, not exact word times.
- Open: the user's review. Ideas not done yet: the reference's "zoom out into a phone" shot, real B-roll photos in
  the fan cards (now drawn mock cards), better sounds once `earshot` can be installed.

## v004 (Dec 18): the user's review of v003
The user: keep the whole script from the very start, cut only silences, fillers and repeats (one seamless take),
no crop (original framing), keep the original background but with a subtle dark studio look, crisp studio light on him.
- `edl.json`: 34 chunks, all zoom 1.0. The intro (0.36-3.73) and the "sky is the limit / companies / competitors"
  lines are back. Still cut: the retakes of "meri ads bhi chal rahi hain" (4.18-8.61), a drawn "tooo", "aaa", and stray "to/aur".
- `base.py`: `PUSH = 0` (no push-in). Cut length 52.9 s.
- `compose3.py`: no cutout scaling, no blur dips. The background is the original frame, darker (x0.55), 20 % less
  saturated, vignetted, with a faint glow behind him. He gets unsharp, +10 % contrast and a warm key. The fan cards
  sit between the background and him; text and the chest cards go in front. `render3.js` writes both layers as transparent PNG.
- `cues3.py` / `scene3.html`: cards on the chest (y 1060-1200). Text is white or neon with a dark shadow, in the lower
  third, or at the top while a chest card shows.

## v005 (Dec 18): natural light, no cutout
The user on v004: the cutout and the separate dark-background / bright-person light looked bad. A test of his second
reference (instagram reel DaLoKggIzuY, orange/blue side lights) was rejected too ("nahi pasand"). He wants the
original image, only lightly treated: a little more light, colour and sharpness, simple.
- v005 = `work/base.mp4` + the light ffmpeg grade in `work/grade.txt` (soft curves lift, contrast 1.05, saturation 1.06,
  slightly warm, unsharp, very light vignette) + the v004 graphics layers (`work/back`, `work/front`) + the v004 audio.
  No matte, no cutout. Built with one ffmpeg command (see the session log; overlay back then front).
- The `/watch` skill (github.com/mathiaschu/watch) is installed in `~/.claude/skills/watch` and downloads Instagram reels.

## v006 (Dec 18): less light, filled cards
The user on v005: the light was a bit too much (too white). Keep it closer to the original. The cards in the
animations looked empty, so fill them with animation (he preferred animation to images).
- Grade (`grade_v006.txt`) is lighter: almost flat curves with a small highlight roll-off, contrast 1.04, saturation 1.05.
- `scene3.html`, all drawn in code with no images:
  - Ad cards: a floating product (shoe or bag), a shine sweep and a bouncing "-50%" or "NEW" tag.
  - Message cards: typing dots and a "just now · Instagram" time.
  - Chat: typing dots before each new message and a "✓✓ seen" tick on the reply.
  - Avatars: a person icon with a pulsing online dot.
  - Versus card: the "Aap" row shows "checking" with dots and a shimmer bar until its value comes in.
- Build: `node render3.js all`, then one ffmpeg command: base + grade + back + front, with the v004 audio.
- **Approved by the user on Dec 18 ("Theek hai ye")**: v006 is final, and he posts it himself.
