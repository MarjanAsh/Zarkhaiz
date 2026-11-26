# QA — work/previews/ecom_reel_v001_preview_mastered.mp4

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
| visual review of frames (clipping, overlays, readability, safe area) | PENDING-MANUAL | open work/logs/qa/ecom_reel_v001_preview_mastered/*.jpg and record findings in qa.md |

Frames: `work/logs/qa/ecom_reel_v001_preview_mastered`
