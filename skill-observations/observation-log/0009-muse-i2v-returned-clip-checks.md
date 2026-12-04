---
id: 9
title: "muse image-to-video: the start still is kept for 2 frames only when it is soft, glasses vanish when hands or a bowed head cover the face, and a route can sit idle for 20 minutes"
status: open
type: open-source
skill: [muse-reference-handoff]
proposes_skill: []
target_file: []
siblings_checked: "no skill-families.md registry in this workspace; observation 5 names the same proposed skill for a different step (how references travel) — not a restatement"
area: "After the hand-off: what to check on a returned image-to-video clip, and how to word the retry"
date: 2026-12-04
session_context: "Kenai-style reel 'Pehla Order' (video/kenai-style-reel/, storyboard_v001.md 'Changes after generation', README 'Muse findings')"
parked_until:
resolved:
resolution:
reference: "video/kenai-style-reel/README.md; clips c_joy_v001, c_loop_v001, m_cool_v001 in video/kenai-style-reel/clips/"
commands_verified: "run — frame sheets of each clip (ffmpeg select + tile) compared with the start still; run — bridge task status polled over HTTP for both accounts"
next_actor:
use_evidence:
escalated:
---

**Issue:** Three things cost a regeneration or a wait in one reel. (1) A close-up start still made by a 1.5x upscale
was shown for frames 0-1 and then replaced by Muse's own redraw of the scene (new room, new glasses frame), while
its report said the supplied first frame was used. Sharp stills (wide, medium) were kept. (2) In a 10 s clip the
character's glasses disappeared after he bowed his head and brought a fist to his mouth. (3) One account left three
video tasks queued for about 20 minutes while the other finished its tasks in 60-90 s each, then the roles swapped.
Clips also come back as 5 s or 10 s (or a 10 s render trimmed to 5 s) regardless of the length asked for.

**Suggested improvement:** Add a returned-clip check to the skill: compare frame 0, frame 4 and the last frame with
the start still (room, framing, glasses, beard) before accepting; never trust the worker's own report. Start stills
must be native-sharp (no upscaled crops); for a close-up, take the start frame from a clip Muse already made. In
prompts, keep hands away from the face and forbid a bowed head when the character wears glasses. Ask for the full
render ("do not trim"). If a route has not claimed a task in 10 minutes, send the same prompt to the other route
under a new idempotency key and say so in the log.

**Principle:** A generator's report about its own output is not evidence; the returned frames are. Check the first
frames and the last frame of every clip against the reference before building on it.
