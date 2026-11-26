---
id: 7
title: "silences.py default -35 dB finds zero pauses in noisy footage; Whisper word edges disagree with measured pauses"
status: open
type: open-source
skill: [video-storyboard]
proposes_skill: []
target_file: ["~/.video-pipeline/scripts/silences.py"]
siblings_checked: "no family registry; video-edit cuts from the EDL the storyboard writes (excluded, it only executes it); video-transcribe produces the word times (noted in its own entry)"
area: "Inputs (pauses); Decide the cut"
date: 2026-11-26
session_context: "e-commerce advice reel storyboard v001 (video/ecommerce-reel/work/storyboards)"
parked_until:
resolved:
resolution:
reference: video/ecommerce-reel/work/analysis
commands_verified: "vp-py silences.py (default -35dB) — run, silences 0 on 5 min of car audio; ffmpeg silencedetect -30dB d=0.18 — run, 69 pauses; -27dB — run, 105 pauses"
next_actor: review
---

**Issue:** Car-interior noise sits around -36 dB RMS, so the default -35 dB threshold reported 0 silences and an empty
proposed_keep, a result the skill would accept as "no pauses". At -30/-27 dB the pauses appeared. They also showed that
turbo word timestamps often stretch a word across a pause (e.g. a 1.56 s "ek"), so cutting on word edges alone would
leave pauses in or clip onsets.

**Suggested improvement:** silences.py should measure the noise floor first (lowest-decile RMS) and set the threshold
about 6-9 dB above it, and print a warning when it finds 0 silences in more than 60 s of speech. The skill should say to
snap cut points to measured pause edges and use word times only to find which pause.

**Principle:** An empty result from a threshold-based detector is a claim about the threshold, not the audio.
