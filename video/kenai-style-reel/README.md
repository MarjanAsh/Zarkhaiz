# "Pehla Order": a silent story reel in the Kenai Film style (Dec 4, 2026)

Final file: `out/pehla_order_reel_v002.mp4` (1080x1920, 24 fps, 22.25 s, H.264 + AAC 48 kHz, loops).
QA: `qa/v002/qa.md` (automated checks all PASS; two WARN on likeness; listening NOT PERFORMED).
v001 (`out/pehla_order_reel_v001.mp4`, `edit_v001.json`, `qa/v001/`) is kept: the same cut with the first loop clip.

The user's request (one message, Dec 4): find the ten most-viewed reels of instagram.com/kenai.film, analyse them,
write a storyboard for an original reel with his character, generate it with Muse through the Muse VPS connector,
edit it 9:16, check the export and deliver. He asked for all four steps in one go, so the usual "plan first, wait
for a yes" stop was not made; v002 waits for his review.

| Step | File |
|---|---|
| 1-2. Top ten and analysis | `analysis.md` (raw answers of the Muse accounts in `research/`) |
| 3. Storyboard (written before any generation) | `storyboard_v001.md`, with "Changes after generation" at the end |
| 4. Clips | `clips/` (704x1248, 24 fps, from Muse), prompts in `shots.json`, start stills in `frames/` |
| 4. Edit | `edit_v002.json` + `assemble.py`; sound `sound.py` -> `out/audio_v001.wav` |
| 4. QA | `qa.py` -> `qa/v002/` |

## Story
Launch night. He is afraid to look at his phone (1 close-up, 2 wide, 3 medium), the first order arrives (4 close-up),
he dances (5 wide), freezes and acts cool (6 medium), the phone buzzes again and he is back in the pose of frame 1
(7 close-up), so the reel loops. No dialogue. Our own music and effects. Three small texts: "LAUNCH NIGHT · 11:47 PM",
the order pill "Pehla order aa gaya!", and the end tag outputdm.com.

## Rebuild
```bash
python3 video/kenai-style-reel/sound.py video/kenai-style-reel/out/audio_raw.wav
ffmpeg -y -i video/kenai-style-reel/out/audio_raw.wav -af "volume=-0.4dB,aresample=192000,alimiter=limit=0.83:attack=2:release=40:level=disabled,aresample=48000" -c:a pcm_s16le video/kenai-style-reel/out/audio_v001.wav
python3 video/kenai-style-reel/assemble.py video/kenai-style-reel/edit_v002.json video/kenai-style-reel/out/pehla_order_reel_v002.mp4
python3 video/kenai-style-reel/qa.py video/kenai-style-reel/out/pehla_order_reel_v002.mp4 video/kenai-style-reel/qa/v002 --cuts 2.625,5.75,8.3,11.25,15.083,19.5
```
Needs ffmpeg, Python with numpy and Pillow. Cheap check before a full export: add `--still 1.0,9.5,20.9` to the
assemble command (writes JPEG frames instead of a video). A new clip: commit and push the start still, submit the
prompt with `muse_submit_task` (mode `video`, the still as a commit-pinned raw URL), then
`python3 video/kenai-style-reel/fetch.py <name>=<task id>` (`@2` after the id for the second account).

## Clips
| Clip | Start still | Muse account, task | Used |
|---|---|---|---|
| `c_loop_v002` | `close_v002` (frame 3 of `c_joy_v001`) | secondary, f7ca96fc | shots 1 and 7 (v002) |
| `c_loop_v001` | `close_v001` | primary, c309f9ad | shots 1 and 7 in v001 only (another room behind him) |
| `w_pace_v001` | `wide_v001` | secondary, 218dca82 | shot 2 |
| `m_tap_v001p` | `medium_v001` | primary, ae667769 | shot 3 |
| `c_joy_v001` | `close_v001` | secondary, 49668de5 | shot 4 |
| `w_dance_v001p` | `wide_v001` | primary, d23c55c6 | shot 5 |
| `m_cool_v002p` | `medium_v001` | primary, 0dcca613 | shot 6 |
| `m_cool_v001` | `medium_v001` | secondary, 04574973 | rejected: the glasses vanish after 3.7 s |
| `m_tap_v001`, `w_dance_v001` | `medium_v001`, `wide_v001` | secondary, efbca761, b7eb6666 | spare takes, arrived after the cut, not reviewed |

Still queued on the secondary account when v002 was finished: m_cool v002 8543aaca (a spare; the bridge has no cancel).

## Muse findings (image-to-video, both accounts)
- A sharp start still (wide, medium) is kept: same room and character for the whole clip.
- The close-up still (`close_v001`, a 1.5x enlarged crop) was shown for two frames and then replaced by Muse's own
  drawing of the scene, on both accounts, although both reports say the still was used as the first frame.
  Check frames 0, 4 and the last frame of every clip; do not trust the report.
- A hand or a bowed head in front of the face can remove the glasses for the rest of the clip. Keep hands below the
  chin in the prompt and say "glasses in every frame".
- A start still taken from a clip Muse made itself is kept for the whole clip (`c_loop_v002`: same room, same
  face as `c_joy_v001`). This is the way to get matching close-ups.
- Clips come back 5 s or 10 s whatever is asked; one account trimmed a 10 s render to 5 s and lost the last action.
- One account can leave tasks queued for 20 minutes while the other runs; they swapped during this session.

## Known limits of v002 (for the user's review)
- The close-ups are Muse's redraw: rounder, more cartoon face, thinner glasses frame. The medium shots show a
  slimmer, younger-looking face. Hair, beard, glasses and black suit are the same in every shot, but it is not one
  identical face from shot to shot, and the close-ups are not the original mascot image.
- Shot 2 has no walking, shot 3 no thumb tap, shot 5 no turn (see the storyboard's change table).
- The music is generated in code (`sound.py`): correct in level and timing, not heard by anyone yet.
- Timings in `analysis.md` are clock estimates by the Muse browser, not measured from the video files.

## Next steps (after the user's review)
1. If the close-up face is not accepted: make a sharp, native-size close-up start still of the ORIGINAL mascot (an
   image edit through the ChatGPT bridge from `mascot/rig/source.webp`, not an enlarged crop) and regenerate
   `c_loop` and `c_joy` from it.
2. A licensed music track instead of the generated bed, if he wants one.
