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
