# QA: pehla_order_reel_v002.mp4

| Check | Result | Evidence |
|---|---|---|
| container / duration | PASS | mov,mp4,m4a,3gp,3g2,mj2, 22.250 s, 23.9 MB |
| video codec | PASS | h264 yuv420p |
| dimensions | PASS | 1080x1920 |
| frame rate | PASS | 24/1 (534 frames) |
| streams | PASS | 1 video, 1 audio |
| audio codec | PASS | aac 48000 Hz 2 ch |
| A/V duration match | PASS | video 22.250000 s, audio 22.250000 s, diff 0.000 s |
| full decode | PASS | no errors |
| black frames (>= 0.2 s) | PASS | none |
| frozen stretches (>= 1 s) | PASS | none |
| integrated loudness | PASS | -14.3 LUFS (target -14 +/- 2) |
| true peak | PASS | -1.5 dBTP (limit -1) |
| silences (>= 0.6 s under -45 dB) | PASS | none |
| single-frame brightness dips/jumps | PASS | none in 534 frames (mean luma 53.5, min 40.4, max 77.3) |
| brightness steps away from cuts | PASS | none |

## Looked at by hand (Dec 4)
| Check | Result | Evidence |
|---|---|---|
| Hook visible at 0 s | PASS | `open_0.0.jpg`: his worried face lit blue by the phone on frame 1; the stakes line is in by 0.6 s; he glances up at the camera at about 1.5-2.2 s |
| Every cut, frame before and after | PASS | `cut_*_before/after.jpg`: no stray frames, no leftover of the start stills (the first two frames of each close-up clip are cut off) |
| Speed changes inside shot 6 (16.875 s, 18.75 s) | PASS | unchanged from v001 (same segments): continuous pose, no jump |
| Loop point (last frame to first frame) | PASS | first and last shots on one sheet (every 6th frame): same clip, same room, same staring-down pose; the end tag has faded out by the last frame |
| Text on face or hands | PASS | `contact.jpg`: stakes line, order pill and end tag sit on his chest below the beard and above the phone, inside the safe band |
| Glasses, beard, hair, suit in every shot | PASS | `contact.jpg` (two frames a second): glasses on in all seven shots |
| Same face in every shot | WARN | The medium shots (3 and 6) show a slimmer, younger-looking face than the close-ups (1, 4, 7), which are rounder and more cartoon. All three close-ups now share one room and face. Same hair, beard, glasses and suit throughout. |
| Match to the original mascot image | WARN | Wide and medium shots start from the original stills and stay close. The close-ups are Muse's own redraw (see the README, "Known limits"). |
| Hands, five fingers | PASS (at contact-sheet size) | no extra or missing fingers seen at two frames a second; not checked frame by frame |
| Sound events against the picture | PASS (measured in v001, same soundtrack and same shots 2-6) | in the export: ting starts at 8.70 s, the drop at 9.60 s, silence 8.35-8.65 s at -37 dB, buzz at 19.76 s; picture: smile starts 8.92 s, look-up 9.42 s, phone glow about 19.8 s |
| Listening (mix, whether the music feels right) | NOT PERFORMED | no way to listen in this session; levels are measured only |
| Playback on a phone / in Instagram | NOT PERFORMED | |
| Frame-by-frame watch at full speed | NOT PERFORMED | checked from the contact sheet (2 frames a second), the cut frames and the per-frame brightness scan |
