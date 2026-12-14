# Talking-head reels 01 and 02 (Dec 13)

The user's own casual, unscripted talking-head recordings (front camera, 720x1280 as received through chat).
Direction (Dec 13, the user): start the page with talking heads, casual and organic, mix of entertainment and
business; Claude edits (cuts, captions, light music, SFX) and tells him how to post. Claude cannot post to
Instagram itself (no organic-posting tool; the Meta Ads connector is ads/boost only).

- `raw/` the two originals (A = uncle storytime, B = bhatija rant). Never overwritten.
- `clips.json` per clip: pauses (ffmpeg silencedetect, -38 dB, 0.35 s), Roman Urdu captions with source times
  (from a Whisper small word-timed transcript, written by hand in Roman Urdu), jump-zoom splits, punchline zoom, boom time.
- `build.py A|B vNNN` renders `out/<name>_vNNN.mp4`: pauses over 0.45 s cut to ~0.25 s (the pause after
  "page to banaya hi nahi" is kept 0.6 s as a comic beat), alternating 1.00/1.07 jump zooms, 1.18 punch-in on the
  punchline, burnt-in captions (Inter ExtraBold, key words yellow), one synthesized low boom on the punchline, a very
  quiet synthesized chord pad (no licence needed), voice compressed, -14 LUFS, 1080x1920 30 fps.
- `POSTING.md` captions, hashtags, times, upload steps.

## v002 (current)
- `out/th01_uncle_v002.mp4` 35.3 s (from 43 s), `out/th02_bhatija_v002.mp4` 33.2 s (from 39.5 s).
- v001 had emoji in captions; Inter has no colour emoji, they drew as outlines; removed in v002 (v001 deleted, never delivered).
- QA: 1080x1920, 30 fps, h264 + aac 48 kHz, -14.1 / -14.5 LUFS, peak -1.5 dBFS, no black frames; frames checked at hook,
  punchline and CTA.
- Not verified: no one has listened to the music bed and boom (made with ffmpeg, earshot install was not allowed);
  caption timing follows Whisper times and pause edges, the user should watch once.
- Source is 720p (chat compression). Ask the user to send future clips as files/Drive for full quality.

## User's decision (Dec 14)
The user approved both v002 edits ("theek hain post karunga") and posts them himself (Video 1 first, Video 2 two
days later). The TikTok for Business connector, now connected, has ads tools only, no organic posting.
Next: read the first 24-48 h numbers (views, average watch time, shares, comments) and make the next talking head.
