# Style sheet: e-commerce advice reel   status: provisional (waiting for approval)

Sources (techniques only, none of their footage, music, logos or text is reused):
- `reference/ref01_DeUhVSFOw6B.mp4`: Sheharyar Nadeem (Ecom Growth), 80.4 s
- `reference/ref02_DTnBDWmEo0A.mp4`: Tathastu Sharma (Ecommerce Business Coach), 49.0 s
- B-roll reference: Instagram carousel by Neonbox Studios, post DcyeaRfmTOi, 7 slides (viewed in the browser; images not downloaded)

Measured values come from `work/analysis/reference/*/metrics.json`. Tags: **[measured]**, **[observed]** (seen in frames), **[guess/default]**.

## Format
- 1080x1920, 30 fps, H.264 + AAC, MP4 (your spec). Both references are 1080x1920 at 30 fps **[measured]**.
- Target length 30-60 s (your spec). The references run 49 s and 80 s **[measured]**.
- Source: 2 selfie clips, portrait 720x1280 at 30 fps (shot 1280x720 with -90° rotation), 7:00 in total **[measured]**. Upscaled 1.5x to 1080x1920, so punch-ins stay at 1.15x or less to keep it sharp.

## Hook (0-3 s)
- Both references open on the talking head with the first spoken words already on screen as a caption at frame 0 **[observed]**.
- ref02 frame 0: one big keyword in the yellow serif ("E-COMMERCE"). ref01 frame 0: a white bold sans word at chest height **[observed]**.
- Cuts in the first 3 s: ref01 has 1 (2.7 s, to a sales-dashboard screenshot), ref02 has 0 (its first B-roll comes at about 3 s) **[measured]**.
- Ours: the strongest line of your message, moved to 0 s if needed, with a big serif keyword, a 1.08x → 1.0x punch-out, a light-sweep flash and a whoosh at 0.0 s. First B-roll card at 2-3 s **[guess/default]**.

## Pacing
- Median shot 2.23 s (ref01) and 2.27 s (ref02); mean 2.98 s and 2.33 s; 27 and 21 shots **[measured]**.
- Ours: a visual change (cut, punch-in, B-roll or graphic) every 1.5-2.5 s. Dead air and pauses longer than 0.25 s go, as do repeated takes and false starts **[guess/default]**.

## Typography (installed locally, both OFL, no download needed)
- **Keyword / headline:** Playfair Display Italic, weight 800-900. This is the closest installed match to the carousel's bold italic serif ("Shopify", "Your Brand Starts Taking Shape.") and to ref02's yellow serif keywords **[observed → chosen]**.
- **Captions / body:** Montserrat 700-800, the same family as ref02's white captions. ref01 uses a Helvetica/Inter-style bold grotesk **[observed]**.
- **Small labels** (step labels like "01 / Discovery"): Montserrat 600, letter-spacing +2 %, 26-30 px **[observed in carousel]**.

## Captions
- 1-3 words per group, one group on screen at a time, synced word by word **[observed: both refs]**.
- Normal words: Montserrat 800, white #F5F3EE, about 62 px, sentence case, soft drop shadow (0 4px 18px, 45 % black), no box **[observed: ref02 ≈ 55-60 px, ref01 ≈ 65 px]**.
- Keywords: Playfair Display Black Italic in lime #E5F25C, 1.6-2x the caption size, on their own line above or below the normal words ("dhyan se / **Sunyega**" pattern) **[observed: ref02]**.
- Active-word effect: the current word pops from 0.85 to 1.0 in 0.18 s with power3.out. Keywords also get a short glow **[guess/default]**.
- Position: centre line at y ≈ 1180 px (ref01 sits at ≈ 1060, ref02 at ≈ 1240) **[measured from frames]**. This stays inside the Reels safe zone: clear of the top 220 px, the bottom 420 px (caption, audio row) and the right 140 px (like/comment/share buttons). Caption width ≤ 860 px, centred with a slight left bias.
- Language: **open question**, see below. Both references caption in Roman Urdu/Hinglish **[observed]**.

## Palette (proposed, Realtime Colors roles)
| Role | Hex | Where it comes from | Use |
|---|---|---|---|
| Text | `#F5F3EE` | warm off-white | captions, body |
| Background | `#0E0F10` | ref02 dark base `#121314` (37 %) **[measured]** | graphic plates, vignette, end card |
| Primary | `#E5F25C` | carousel lime headline **[observed]** | keywords, serif headlines, progress marks |
| Secondary | `#ECE6DA` | ref white cards `#FCFCFC` warmed toward ref tones `#D9D1CE` **[measured]** | carousel-card paper, icon chips |
| Accent | `#FF8A3D` | warm tungsten glow of carousel and ref01 `#DBB893` **[measured]** | light leaks, glow, small icons (never small text on light) |

Contrast against Background: text 17.3, primary 15.7, secondary 15.4, accent 8.2 (all pass AA).
Live preview: https://www.realtimecolors.com/?colors=f5f3ee-0e0f10-e5f25c-ece6da-ff8a3d

## Colour grade and light effects (your footage)
- The raw footage is flat overcast daylight inside a car: beige headliner, bright windows, saturated red T-shirt **[observed]**. The references are warm, moody and darker: mean luma 115-128/255, dark 32-37 % of the frame **[measured]**.
- Grade: contrast +, blacks lowered, warm highlights / neutral-cool shadows, red saturation about -15 % (the T-shirt otherwise dominates), skin protected, 25 % edge vignette, light film grain (2-3 %) **[guess/default]**.
- Light effects: soft amber light sweep across the frame on section changes, a gentle bloom on keywords, and a warm light leak on the hook and the CTA. Never more than one at a time **[observed in carousel/ref01 mood → chosen]**.
- Option (asked below): darken and soften the car background with local person segmentation, so you pop the way the references do against dark walls.

## Framing, B-roll and zooms
- Talking head: face in the upper third, eyes at about 33-38 % of height, framed like ref02 **[observed]**.
- Punch-ins: 1.0 → 1.12x on emphasis, 1.08 → 1.0x punch-outs after cuts, hard cuts between sentences. Max 1.15x because of the 1.5x upscale **[guess/default]**.
- B-roll: about 30-40 % of the runtime (ref01: white graphic pages + stock video; ref02: rounded image cards on white, icon circles, screenshots) **[observed]**.
- **Carousel B-roll cards** (input 3): 3:4 editorial cards in the Neonbox look. Warm moody studio scene, you in the centre, lime italic-serif headline top-left, small white sans subline, a "0X / Step" label top-right, dark vignette, rounded 28 px corners, drop shadow. They slide in as a carousel stack (card swipe with a slight 3D tilt) on the key points **[observed → chosen]**.

## Motion
- Entries: 0.25-0.4 s with power3.out / expo.out. Exits: 0.2 s power2.in. Stagger 0.04-0.06 s per word **[guess/default, from frame steps]**.
- Ideas borrowed from motion-primitives.com (patterns only, re-made in HyperFrames/GSAP): blur-in text reveal (`text-effect`, fade-in-blur), shimmer on the CTA (`text-shimmer`), counting numbers (`animated-number`), spotlight/glow on cards (`spotlight`, `glow-effect`), a carousel card swipe (`carousel`), tilt on cards (`tilt`).
- Transitions: whip-blur or zoom-blur cut (0.2 s), a light-sweep wipe on section changes, and card-slide for B-roll. No cheesy wipes **[guess/default]**.

## Audio
- Both references hit -14.2 LUFS integrated, LRA 2.8-3.2 LU, true peak -0.6 / 0.0 dBTP, silence ratio 0 (music under the whole video) **[measured]**.
- Ours: voice first at -14 LUFS, true peak ≤ -1 dBTP. Music bed ducked 15-18 dB under the voice, rising about 6 dB in gaps. Soft whoosh on transitions, a tick/pop on keyword pops, a riser into the CTA, max one SFX per second **[guess/default]**.
- Music: royalty-free / licensed only (the source is named in `assets/music/LICENSES.md`). Mood: modern minimal deep-house or lo-fi trap with a clean beat, 100-120 BPM **[guess/default]**.

## Do / Don't
- Do: one idea per screen, big lime serif keywords, warm moody grade, clean premium cards, plenty of negative space.
- Don't: emoji walls, neon gradients, more than two fonts, captions under the Reels UI, swish on every cut, frozen or blinking frames, low-res stretched stock.

## Open questions (for you)
1. Caption language: Roman Urdu (as in both references), Urdu script or English?
2. B-roll faces: local composite of your face from the clips (free, nothing uploaded), or AI-generated editorial photos of you (needs your face uploaded to an image service and has a cost)?
3. Background treatment: keep the car as it is (graded) or darken/soften it with person segmentation?
