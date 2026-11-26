# QA — work/previews/ecom_reel_v002_preview_mastered.mp4

Automated overall: **WARN** (manual items listed separately)

| Check | Status | Detail |
|---|---|---|
| container/duration | PASS | 58.800s, format mov,mp4,m4a,3gp,3g2,mj2 |
| video codec | PASS | h264 High yuv420p |
| pixel format | PASS | yuv420p |
| dimensions | PASS | 1080x1920 (want 1080x1920) |
| fps | PASS | 30.000 (want 30.0) |
| audio codec | PASS | aac 48000 Hz ch=2 |
| A/V stream duration match | PASS | video 58.800s audio 58.800s |
| stream count | PASS | 1 video, 1 audio, total 2 |
| full decode | PASS | 0 decoder messages |
| unintended black frames | PASS | 0 spans [] |
| unintended frozen frames (>=1s) | PASS | 0 spans [] |
| audio clipping (sample peak) | PASS | max sample peak -1.193147 dBFS |
| true peak | PASS | -1.2 dBTP (target <= -1) |
| integrated loudness | PASS | -14.1 LUFS (social target about -14) |
| long silences (>=1.5s, -45dB) | PASS | at [] |
| speech intelligibility / music ducking | NOT PERFORMED | needs listening, or a stem-separated loudness comparison |
| lip sync (AV offset) | NOT PERFORMED | only stream durations compared; watch a speaking shot to confirm |
| caption timing/length rules | WARN | g19 shorter than 0.3s |
| caption spelling | NOT PERFORMED | automatic spell-check unavailable for Urdu/Hindi/Roman Urdu: read captions.json + frames |
| visual review of frames (clipping, overlays, readability, safe area) | PENDING-MANUAL | open work/logs/qa/ecom_reel_v002_preview_mastered/*.jpg and record findings in qa.md |

Frames: `work/logs/qa/ecom_reel_v002_preview_mastered`

## Manual review (Claude, 2026-11-26)
| Check | Status | Evidence |
|---|---|---|
| lip sync, late in the film | PASS | `lips_paise.jpg` 47.88-48.21 s: lips closed on the frame of the audio dip (-30 dB) for "paise", within 1 frame |
| lip sync, early in the film | PASS | `lips_business.jpg` 6.75-7.11 s: closure frames match the -41/-45 dB dip for "business", within 1 frame |
| hook at 0 s | PASS (soft) | `open_0.0.jpg`: face, flash and zoom-out; first caption appears at 0.10 s, so frame 0 has no text |
| captions in safe band, not over the face | PASS | `contact.jpg`: top captions end at y≈630 above the head (head top ≈690), card captions at y≈1220-1320; nothing in the top 168 px or under the right rail |
| caption readability | PASS | dark pill behind white Montserrat; karaoke reveal (phrase dim, spoken word bright); keyword spacing fixed in v002 |
| cuts / seams | PASS | `manual_strip.jpg` (cut C3b, F3): zoom step or card at each cut, no stray frames |
| B-roll cards / end card | PASS | cards 1-3, "how it works" fan, end card with @Zarkhaizofficial held 2.7 s |
| caption spelling | MANUAL ONLY | Roman Urdu written by Claude word by word from the Urdu transcript; not proofread by the user |
| music under voice | ESTIMATED, NOT HEARD | bed set to 0.15 (~-16 dB) under the voice, dipped to 0.08 before "apna business"; nobody has listened |
| clicks at mid-speech cuts (C3a→C3b 19.0 s, D2 end 22.5 s) | NOT PERFORMED | needs listening; 8 ms fades at every cut |
