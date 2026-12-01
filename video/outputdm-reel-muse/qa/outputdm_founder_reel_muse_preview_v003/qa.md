# QA — video/outputdm-reel-muse/out/outputdm_founder_reel_muse_preview_v003.mp4

Automated overall: **PASS** (manual items listed separately)

| Check | Status | Detail |
|---|---|---|
| container/duration | PASS | 38.698s, format mov,mp4,m4a,3gp,3g2,mj2 |
| video codec | PASS | h264 High yuv420p |
| pixel format | PASS | yuv420p |
| dimensions | PASS | 1080x1920 (want 1080x1920) |
| fps | PASS | 25.000 (want 25.0) |
| audio codec | PASS | aac 48000 Hz ch=2 |
| A/V stream duration match | PASS | video 38.680s audio 38.698s |
| stream count | PASS | 1 video, 1 audio, total 2 |
| full decode | PASS | 0 decoder messages |
| unintended black frames | PASS | 0 spans [] |
| unintended frozen frames (>=1s) | PASS | 0 spans [] |
| audio clipping (sample peak) | PASS | max sample peak -1.140222 dBFS |
| true peak | PASS | -1.1 dBTP (target <= -1) |
| integrated loudness | PASS | -14.2 LUFS (social target about -14) |
| long silences (>=1.5s, -45dB) | PASS | at [] |
| speech intelligibility / music ducking | NOT PERFORMED | needs listening, or a stem-separated loudness comparison |
| lip sync (AV offset) | NOT PERFORMED | only stream durations compared; watch a speaking shot to confirm |
| caption checks | NOT PERFORMED | no --captions file given |
| visual review of frames (clipping, overlays, readability, safe area) | PENDING-MANUAL | open video/outputdm-reel-muse/qa/outputdm_founder_reel_muse_preview_v003/*.jpg and record findings in qa.md |

Frames: `video/outputdm-reel-muse/qa/outputdm_founder_reel_muse_preview_v003`

## Manual review (Dec 1)
| Check | Status | Evidence |
|---|---|---|
| hook visible at 0 s | PASS | he is in frame from the first frame; no headline graphic yet |
| captions in the safe band, off the face | PASS | caption box y 1186-1314; it does cover the hands in some medium shots |
| caption spelling | PASS (manual) | text comes from `video/outputdm-reel/timeline.json`, compared by eye on 21 frames |
| same person in every shot | WARN | recognisably him in all nine; the room behind him differs between medium shots (s1/s2/s4 wood panels, s6/s7 shelves) and the face is a little sterner in s4 |
| lip sync | WARN | mouth moves with the words in all nine shots (judged on stills, not measured against the audio) |
| acting | WARN | s5: eyes closed and a strained face for a moment; s7: he looks down at his hand around the cut gesture |
| cards | PASS | since / system / end cards readable, captions do not cover card text |
| music ducking, intelligibility | NOT PERFORMED | needs listening; the audio is the v021 mix (voice + bed + old effects) |
| frame-by-frame watch at normal speed | NOT PERFORMED | only 21 stills and the per-clip strips were inspected |
