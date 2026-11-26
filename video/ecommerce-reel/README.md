# E-commerce advice reel (talking-head selfie, Urdu)

A 30-60 s Instagram Reel (1080x1920, 30 fps, H.264/AAC, -14 LUFS) cut from two selfie clips of the speaker in a car.
His message: e-commerce needs patience; no agency or hire has a magic lamp; follow a process.

Final files: none yet (waiting for storyboard approval).

## Sources (local only, never committed or uploaded)
- `raw footage/clip02_E2AF3BE1.mp4`: 5:00, 720x1280 portrait, the START of the talk.
- `raw footage/clip01_CCA9FE87.mp4`: 2:00, the END of the talk (ends with "thank you").
  The user attached them as CCA9 then E2AF ("join in the order given"), but the speech runs E2AF → CCA9: clip02 stops
  mid-thought and clip01 continues it. This is flagged to the user (2026-11-26) and still open.
  Originals: `~/Downloads/CCA9FE87-…MP4`, `~/Downloads/E2AF3BE1-…MP4` (copied as APFS clones, read-only).
- References: `reference/ref01_DeUhVSFOw6B.mp4` (Sheharyar Nadeem), `reference/ref02_DTnBDWmEo0A.mp4`
  (Tathastu Sharma), downloaded with yt-dlp, no cookies. B-roll reference: Instagram carousel DcyeaRfmTOi (Neonbox
  Studios, 7 slides), viewed in the built-in browser and not downloaded.

## v001 (2026-11-26): pre-production, waiting for approval
- Toolchain doctor: all OK; 3 "missing skill" FAILs are false (the skills are installed as plugins).
- Transcript: Whisper turbo, Urdu forced (`work/transcripts/full_transcript_v001.md`, probable mishearings listed
  there). small/auto picked Hindi and was rejected.
- Style sheet: `style-sheet.md` (provisional). Palette `#F5F3EE / #0E0F10 / #E5F25C / #ECE6DA / #FF8A3D`, fonts
  Playfair Display Italic + Montserrat (installed).
- Grade test still: `work/previews/stills/grade_compare_v001.jpg` (local only).
- Storyboard + EDL: `work/storyboards/ecom_reel_storyboard_v001.md`, `ecom_reel_edl_v001.json`: 25 segments, 57.6 s,
  the hook moved from c2 2:22 to the front.
- B-roll concepts: `work/storyboards/broll_concepts_v001.md` (5 carousel cards; face option A local composite vs
  B AI photos with face upload).
- Open questions to the user: approve cut, hook move, caption language, name/handle/CTA, B-roll face option,
  background treatment, music source (HeyGen sign-in or own track), clip order, push to the public repo.

## Rebuild notes
- Word timings: `work/transcripts/ecom_reel_v001.rebased.words.json` was made with a source-aware inline rebase
  (`captions.py rebase` ignores the `source` field; see skill observation 0008).
- Pauses: `work/analysis/*.sil-30.tsv` / `*.sil-27.tsv` (ffmpeg silencedetect; `silences.py` at its default -35 dB
  finds none because the car noise floor is about -36 dB).
