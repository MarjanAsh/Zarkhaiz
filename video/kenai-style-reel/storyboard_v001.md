# "Pehla Order" (The First Order): storyboard v001 (Dec 4, 2026)

Written BEFORE any animation was generated. Reference for storytelling, pacing and animation: the ten most-viewed
reels of @kenai.film (`analysis.md`). Nothing of theirs is reused: the story, the character, the room, the music
and the text are our own.

## The story in one line
Launch night. Zarkhaiz is alone in the office, afraid to look at his phone. He looks. It is the first order. He
celebrates like nobody is watching, remembers he is a founder in a suit, acts cool again, and the phone buzzes
once more.

No dialogue. Music and three sounds carry it (phone buzz, notification, nothing on his movements).

## Character (kept exactly as the reference)
Source of truth: `mascot/rig/source.webp` (the original mascot) and the approved Muse-look start frames made from it
(`video/outputdm-reel-muse/frames/wide_v001.png`, `medium_v003.png`). Stocky build, about 5.6 heads tall, round full
face, big dark swept-back hair, thick eyebrows, short full dark beard, large clear thin-frame glasses, black suit,
black shirt, black belt with a silver buckle, black shoes. Room: the dark office with warm gold light strips.
Every clip starts from one of three stills of this exact character, so his face and proportions are set by the
reference at frame 1 of every shot:

| Still | File | Shot size |
|---|---|---|
| W | `frames/wide_v001.png` | wide, full body |
| M | `frames/medium_v001.png` (= medium_v003 of the founder reel) | medium, waist up |
| C | `frames/close_v001.png` (a 1.5x crop of M) | close-up, head and shoulders |

## Format
1080x1920 (9:16), 24 fps (Muse's native rate, no conversion), about 22 s, 7 shots, average shot about 3.2 s.
Camera moves are slow push-ins added in the edit, so the generated clips stay locked off and the face stays stable.

## Shots

| # | Time (s) | Still | Framing | Character action and expression | Camera | Sound | Technique from the analysis |
|---|---|---|---|---|---|---|---|
| 1 | 0.0-2.6 | C | Close-up, face fills the frame | Already mid-moment on frame 1: head tipped down, eyes on the phone he holds just below the frame, cool screen light on his face, brows drawn together, he swallows; one quick glance up at us at about 1.8 s, then back down | Slow push-in 100 -> 107 % | Phone buzz on frame 1 and again at 0.9 s; one low held note, no beat | T1: open on a face in trouble, no text explaining it |
| 2 | 2.6-5.8 | W | Wide, full body, the empty office around him | Phone in his right hand; he paces two steps toward the desk and back, free hand rubbing the back of his neck, looks at the phone, looks away, breathes out | Locked | Slow heartbeat pulse under the held note | T2: go wide to show he is alone, then tighten |
| 3 | 5.8-8.6 | M | Medium, waist up | Lifts the phone to chest height, shuts his eyes, deep breath (shoulders rise), opens one eye, thumb taps the screen | Push-in 100 -> 104 % | Pulse speeds up, then everything cuts to silence at 8.3 s | T2 (tightening), T4 (silence before the turn) |
| 4 | 8.6-11.8 | C | Close-up | Tense eyes on the phone, then eyes go wide, brows shoot up, a beat of disbelief, and a huge smile spreads; he looks up at us, delighted | Push-in 100 -> 110 % | Notification "ting" at 8.7 s; the beat drops at 9.6 s as the smile lands. Graphic: a notification pill rises from the bottom, "Pehla order aa gaya!" (9.0-11.6 s) | T3: the payoff is a reversal read on the face in close-up; T4: the cut and the drop land together |
| 5 | 11.8-15.4 | W | Wide, full body | Both fists up, a small jump, a happy little dance, a turn on the spot: big, whole-body, a little clumsy in the suit | Locked | Full upbeat music | T5: the whole body tells the feeling, the camera stays out of the way |
| 6 | 15.4-19.8 | M | Medium, waist up | Freezes mid-dance with his arms still out, eyes flick left and right (did anyone see?), lowers his arms, clears his throat, straightens both lapels, pushes his glasses up, gives us a composed deadpan look, and the smirk leaks out | Locked | Music drops to a muffled, far-away version for the freeze (15.4-17.6 s), then comes back | T5: calm in the middle of chaos, played as a gag; second small payoff |
| 7 | 19.8-22.4 | C | Close-up | The phone buzzes again: the smirk goes, his eyes drop to the phone, brows draw together: the exact pose of frame 1 | Slow push-in 100 -> 105 % | Buzz at 20.0 s; music stops dead on the last frame. Small end tag near the bottom from 20.4 s: OutputDM logo, outputdm.com | T6: the last frame is the first frame, so the reel loops |

Shots 7 and 1 are cut from the SAME generated clip (first half = shot 7, second half = shot 1), so the loop point is
continuous motion, not a look-alike.

## On-screen text (ours; the reference reels use none)
- 0.3-2.4 s, lower third, small: "Launch night · 11:47 PM" (sets the stakes without a voice).
- 9.0-11.6 s: notification pill "Pehla order aa gaya!" with a gold tick, rising from the bottom edge where the phone is.
- 20.4-22.4 s: end tag, logo + outputdm.com.
All three sit on his black suit in the lower third (y about 1180-1330 of 1920), never on his face or hands, inside
Instagram's safe band. Fonts: Jost and Playfair Display (the brand fonts already in the repo, SIL OFL).

## Sound plan
- Music: our own bed, generated for this cut (no samples, no third-party track): a low note and heartbeat pulse for
  0-8.3 s, silence 8.3-8.7 s, an upbeat groove from 9.6 s, muffled for the freeze in shot 6, a hard stop on the last
  frame so the loop restarts on the buzz.
- Effects: phone buzz (0.0, 0.9, 20.0 s), notification ting (8.7 s). No sound on his movements (standing rule).
- Mix to about -14 LUFS, true peak under -1 dB.

## Generation plan (after this storyboard)
Seven shots from six Muse image-to-video clips (5 s, 704x1248, 24 fps each), each started from W, M or C; the acting
prompts are in `shots.json`. Each clip is checked on a frame strip against the reference (face, glasses, beard, hair,
build, five fingers, room) before it is accepted; a failed clip is regenerated once with a corrected prompt.
Then `assemble.py` cuts, pushes in, adds the three graphics and the sound, and `video-export-qa` checks the export.

## Changes after generation (Dec 4, what the finished v001 actually is)
The story, the seven shots and their order are as above. What changed, and why:

| # | Final time (s) | Clip used | Change from the plan |
|---|---|---|---|
| 1 | 0.0-2.625 | `c_loop_v001` 2.42 s on | He is already staring down at the phone; the planned glance up at the camera is not in the clip (Muse cut a 10 s render to 5 s). |
| 2 | 2.625-5.75 | `w_pace_v001` 1.5 s on | He shifts his weight, looks at the phone and rubs his neck; he does not walk two steps. |
| 3 | 5.75-8.3 | `m_tap_v001p` 2.3 s on | Phone up, worried, eyes shut, deep breath. The one-eye peek and the thumb tap are not in the clip. The shot ends at 8.3 s (the start of the silence) instead of 8.6 s. |
| 4 | 8.3-11.25 | `c_joy_v001` 2.05 s on | 0.4 s of tense staring in silence, ting at 8.70 s, the smile starts at 8.92 s, he looks up laughing at 9.42 s, the beat drops at 9.6 s. Ends on a beat at 11.25 s so the dance gets more time. |
| 5 | 11.25-15.083 | `w_dance_v001p` 1.0 s on | Crouch, jump with both fists up, fist-pump dance. No full turn on the spot. |
| 6 | 15.083-19.5 | `m_cool_v002p` | The clip is 10 s, the shot 4.4 s: the frozen smile and the eye flick play at normal speed (clip 0.6-2.4 s), lowering the arms and straightening the lapels play at 2.6x (clip 2.4-7.3 s), the deadpan look at normal speed (clip 7.3-8.0 s). No throat-clearing and no pushing the glasses up: in the first try (`m_cool_v001`) the glasses vanished when his fist and bowed head covered his face. The smirk at the end of the clip is not used; shot 7 opens on a smirk. |
| 7 | 19.5-22.25 | `c_loop_v001` 0.75 s on | Smirk at the camera, the phone lights up at about 19.85 s (buzz at 19.75 s), eyes drop, worry: the pose of frame 1. |

- Cut times moved onto the music: one bar is 2.2 s (109 BPM), the beat drops at 9.6 s, and the cuts at 11.25, 15.08
  and 19.5 s sit on beats. Length 22.25 s.
- Text moved lower, onto his chest between the beard and the phone (y about 1425-1470 of 1920), because in the
  close-ups the beard reaches the old position. Sizes went up (stakes line 52 px, end tag 80 px). Times: stakes
  0.3-2.4 s, order pill 9.2-11.2 s, end tag 20.6-22.2 s.
- Loop: shots 7 and 1 are two parts of the same clip, both in the still, staring-down pose (clip 3.5 s at the end of
  the reel, clip 2.42 s at the start), so the loop is a match of pose, not continuous motion as planned.
- Close-up look: Muse showed the close-up start still for two frames and then drew its own version of the scene
  (a rounder, more cartoon face, thinner glasses frame, a different blurred room). Those two frames are cut off.
  The two close-up clips also have slightly different blurred rooms behind him. See the README, "Known limits".

### v002 (Dec 4, later the same day)
Shots 1 and 7 now come from `c_loop_v002` (10 s), a clip started from a frame of `c_joy_v001`, so all three
close-ups share one room and one face. Shot 1 = clip 5.0 s on: staring down, and the planned glance up at the camera
is back, at about 1.5-2.2 s. Shot 7 = clip 0.75 s on: smirk, the phone lights up at about 19.8 s, eyes drop.
Nothing else changed. v001 is kept.
