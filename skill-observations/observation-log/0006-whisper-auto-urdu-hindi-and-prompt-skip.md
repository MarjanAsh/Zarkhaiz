---
id: 6
title: "Whisper auto-detect on small picks Hindi for Pakistani Urdu-English speech; an initial prompt can also skip a false start"
status: open
type: open-source
skill: [video-transcribe]
proposes_skill: []
target_file: []
siblings_checked: "no family registry; video-storyboard consumes the words but does not choose the model (excluded, its Inputs section)"
area: "Models; Language & script rules; Review"
date: 2026-11-26
session_context: "e-commerce advice reel, transcribing 7 min of car selfie footage (video/ecommerce-reel/work/transcripts)"
parked_until:
resolved:
resolution:
reference: video/ecommerce-reel/work/transcripts/full_transcript_v001.md
commands_verified: "vp-py transcribe.py --language auto (small) — run, detected Hindi, unusable Devanagari; --model turbo --language ur --prompt ... — run, usable; turbo no-prompt on first 34 s — run, heard speech at 27-34 s that the prompted run dropped"
next_actor: review
---

**Issue:** The skill's default run (`small`, `--language auto`) detected Hindi for a Pakistani speaker and wrote
word-salad Devanagari for both clips; the run had to be stopped and redone with turbo + `--language ur`. The redone
run used `--prompt`, and in that run turbo produced one 25 s segment at the start and silently dropped a 7 s false start
(speech confirmed by RMS and a no-prompt pass).

**Suggested improvement:** In "Run": when the speaker is likely Urdu/Hindi code-switching and turbo is cached, start
with turbo + forced language instead of small/auto. In "Review": for every gap > 3 s in the words, check speech energy
there and re-run that window without the prompt before treating it as silence.

**Principle:** Language auto-detection on a small model is a guess. When the cost of a wrong guess is a full re-run,
force the known language. A gap in an ASR transcript is a claim about the audio that has to be verified.
