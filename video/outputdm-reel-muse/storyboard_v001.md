# Founder reel, Muse look: storyboard v001 (Dec 1, 2026) — WAITING FOR THE USER'S APPROVAL, nothing rendered

Same script, voice and word times as `video/outputdm-reel` (`lines.json`, `vo/l01..l09.wav`, `timeline.json`).
Format 1080x1920, 38.75 s. Character: the approved Muse look (tests in `video/muse-i2v/`).
Each shot = one start frame (ChatGPT edit of the original mascot, checked against the original) -> one Muse
image-to-video clip (5 s, mouth closed, eyes open, head within about 10 degrees while he speaks) -> LatentSync
lip-sync with that line's voice (Modal) -> frame check. Cuts fall in the pauses between lines.

Scene (proposed, the user decides): the dark office with warm gold light of the client's own image
`mascot/office-v2/03_front_smile.png`, two camera set-ups only, so the room and the man are identical at the first
frame of every clip: M = medium (waist up), W = wide (full body).

| # | Time (s) | Line (voice) | Set-up | Acting (mouth by lip-sync) | Graphics, big and bold | Notes |
|---|---|---|---|---|---|---|
| 1 | 0.00-4.05 | Marketing pe paisa lag raha hai, lekin customers nahi aa rahe? | M | worried look, small shrug, both palms open and up on "customers nahi" | headline: "Paisa lag raha hai... customers?" | hook: first frame already shows him and the headline |
| 2 | 4.05-7.60 | Assalam o Alaikum! Main Zarkhaiz, OutputDM ka founder. | M | hand to chest and a small bow in the pause BEFORE the line, then eyes on camera, warm smile, hand opens toward the viewer on "founder" | name tag: Zarkhaiz, Founder, OutputDM + logo | the bow no longer covers the words (fault of the test clip) |
| 3 | 7.60-13.85 | 2018 se, Lahore se, Pakistan aur UAE ke businesses ke saath kaam kar rahe hain. | W, then graphic | W for 5 s: relaxed stance, one hand sweeps to the side on "Pakistan aur UAE"; last 1.25 s full-screen graphic | "Since 2018", then map pins Lahore -> Pakistan, UAE | line is 5.8 s, a Muse clip is 5 s: the graphic covers the rest |
| 4 | 13.85-17.10 | Zyada tar businesses teen jagah customers kho dete hain. | M | raises three fingers at chest height on "teen jagah", serious face | big "3" | finger count is the riskiest hand pose: checked frame by frame, redone if wrong |
| 5 | 17.10-21.75 | Log aap ko dhoond nahi paate, aa kar rukte nahi, ya follow-up hi nahi hota. | W | counts one, two, three with small hand beats (no exact finger shapes), slight head shake | three cards tick in on the three phrases: Visibility, Conversion, Follow-up | cards beside him, never over his face |
| 6 | 21.75-27.55 | Hum content, ads, website, SEO aur automation ko ek system mein jodte hain. | graphic, then M | first 0.8 s graphic; then M 5 s: both hands apart, then brought together on "ek system" | five chips (Content, Ads, Website, SEO, Automation) fly together into one ring | line is 5.4 s: the graphic covers the start |
| 7 | 27.55-31.25 | Aur sirf wohi karte hain jo aap ke business ko waqai chahiye. | M, a little closer | calm, confident; flat hand cuts down once on "sirf wohi", small nod on "waqai chahiye" | one line: "Sirf wohi jo aap ko chahiye" | close-up of the face: the likeness check matters most here |
| 8 | 31.25-34.25 | Free Digital Growth Review ke liye abhi WhatsApp karein. | M | points to the camera on "abhi", friendly smile | WhatsApp card: +92 344 4441724, "Free Digital Growth Review" | |
| 9 | 34.25-38.75 | OutputDM dot com. | W, then end card | open hand presents to the side, small nod, holds the smile | end card: logo, outputdm.com, WhatsApp, @outputdm | last 2.5 s: he holds, the card stays |

Captions: Roman Urdu, 1-3 words, the spoken word highlighted (as in the old reel), from the real word times.
Music: one free bed, ducked under the voice; strongest moves (shots 1, 6, 8) on its accents. No sound on his movements.
Finishing: cuts only in the pauses, M and W alternate so no cut is same-size to same-size; light grade to keep the
gold room consistent; `video-export-qa` after the render, frame-by-frame check of every head turn, expression and cut.

## Checks per shot before it is accepted
Face strip against the original (same scale), face ratios within a few percent of frame 1 in frontal frames,
head width / height against 0.160, five fingers, glasses on, no flicker, mouth follows the words.

## Not known yet (to test before the batch, one clip each)
- Lip-sync on a wide shot (small face): only tested on a close shot.
- Whether Muse keeps a 9:16 start frame at 9:16 and at what size (tests gave 960x960 and 832x1040): the final may
  need an upscale to 1080x1920.
- The room staying the same through 5 s of motion.
- Cost on Muse per clip is not visible to me. Modal: about 3.5 GPU-minutes per lip-sync, about 35 minutes for the reel.
- Frame rate: Muse gives 24 fps, LatentSync returns 25 fps; the final would be 25 fps (the old 60 fps rule was for the
  sprite character and cannot apply to generated footage without frame interpolation).

## Order of work after approval
1 the two start frames (M and W) -> show the user; 2 one wide-shot lip-sync test; 3 the nine clips, each checked;
4 assembly with captions, graphics and music -> preview; 5 final + QA.

## Progress (Dec 1): storyboard approved by the user ("Haan, approve hai"); start frames
- The ChatGPT (Codex) bridge failed on every job, even a one-word ping ("Codex failed; inspect the private VPS job
  log"); cause not visible from here (usage limit or sign-in on the VPS). `gen_frames.py` is ready for when it is back.
- Wide frame made with Muse instead (`media.generate_image`, task ca51a32f..., three reference URLs):
  `frames/wide_muse_a.png` (1152x2048, true 9:16). The task ends as `needs_review` because the bridge only accepts a
  video-mode task as completed with an MP4; the image asset is there and downloads normally.
- Result against the original (`frames/wide_muse_a_vs_original.jpg`): polished, the right room and clothes, BUT Muse
  redrew him as a much more cartoon version: the head is far bigger against the body (about 3.5 heads tall by eye,
  original 5.6), large round cartoon eyes, a simpler face. That is a change of the character, so it is shown to the
  user for a decision before any clip is made from it.

## Start frames v001 (Dec 1): the user chose the ORIGINAL proportions ("Asal wala rakho")
- Two more Muse edits with strict "background only, do not redraw" prompts (`frames/wide_muse_b.png`, `wide_muse_c.png`):
  the face matched the reference (15 face ratios within about 1-5 %), but the body came out slimmer and taller both
  times. Muse's image tool does not keep his stocky silhouette.
- Solution: the room is generated EMPTY (`frames/office_plate_v001.png`, Muse, 1280x1920; a first try on
  muse_secondary came back flagged without an image) and the man is the client's own image
  (`mascot/rig/cutout_full.png`, shape untouched) placed on it by `compose_start.py`: warm grade, thin gold rim,
  contact shadow, faint floor reflection. Pasting him over Muse's man was tried first and left that man's hands and
  shoes showing. The cutout file also holds faint hand drawings; only its biggest piece is used.
- `frames/wide_v001.png` and `frames/medium_v001.png` (1080x1920), beside the original:
  `frames/start_frames_v001_vs_original.jpg`. The medium frame enlarges a 412 px head, so it is a little soft.
- Muse image tasks end as `needs_review` (the bridge wants an MP4 for a video-mode task); the image asset still downloads.
- Still open: the arms are in the original's spread pose in both frames (Muse relaxed them in the body test); the
  Codex bridge is still failing.

## Preview v003 (Dec 1): `out/outputdm_founder_reel_muse_preview_v003.mp4` — rough cut, waiting for the user's review
1080x1920, 25 fps, 38.7 s. Built by `assemble.py` from `edit_v001.json`. QA: `qa/outputdm_founder_reel_muse_preview_v003/qa.md`
(automated PASS; manual warnings and two checks not performed are listed there).
- Clips (Muse, 704x1248, 24 fps, upscaled): accepted s1_v003, s2_v001, s3_v001, s4_v002, s5_v001, s6_v002, s7_v001,
  s8_v001, s9_v001. Rejected: s1_v001 (face became another man; soft start frame), s1_v002 (crying face),
  s4_v001 (two fingers instead of three; v002 uses an open hand, no counting), s6_v001 (looked down for 2 s).
- Medium start frame: `frames/medium_v003.png` = medium_v001 with the sharp head of `design/head_front.png` fitted on
  the landmarks (`sharpen_head.py`); this fixed the identity loss in medium shots.
- Lip-sync: LatentSync on Modal, all nine shots (about 3 min GPU each, three workflow runs on `modal-lipsync`);
  synced clips in `sync/`. s6 is used from 1.2 s on (the room jumps in its first second); the system card covers
  21.75-23.75 s instead.
- In the cut: since card (12.60-13.85), system card (21.75-23.75), end card (36.55-38.75), Roman Urdu captions with
  the spoken word highlighted (y 1250). NOT in the cut yet: headline, name tag, big 3, three leak cards, WhatsApp card:
  in these framings they would cover his face or hands, so they need a layout decision. Audio = the v021 mix
  (voice, music bed and the old reel's effects), not a new mix; music is not re-timed to the new moves.
- Known flaws: the room differs between medium shots; captions cover the hands in some shots; small upscale softness.
