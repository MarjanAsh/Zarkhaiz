---
id: 11
title: "edl_cut.py drifts audio against video: video segments round up to whole frames, audio is cut exactly"
status: open
type: open-source
skill: [video-edit]
proposes_skill: []
target_file: ["~/.video-pipeline/scripts/edl_cut.py"]
siblings_checked: "no family registry; video-storyboard writes the EDL times (excluded: it could snap them, noted in Suggested improvement); video-export-qa should catch it (its AV-sync check did not run here yet)"
area: "Steps 1 (base cut)"
date: 2026-11-26
session_context: "e-commerce advice reel base cut v001, 25 segments from 2 clips"
parked_until:
resolved:
resolution:
reference: video/ecommerce-reel/work/tools/cut_exact.py
commands_verified: "ffprobe on work/renders/ecom_reel_v001.mp4 — run, video 1732 frames = 57.733 s vs EDL 57.56 s; cut_exact.py — run, video 1728 frames and audio both 57.600 s"
next_actor: review
---

**Issue:** edl_cut.py trims each segment's video with `trim=si:so` (whole frames, effectively rounded up) and its audio with
an exact `atrim`, then concatenates both streams. Every segment adds up to one frame of video lead, so over 25 cuts the
picture ran 0.17 s (5 frames) behind the voice at the end, which is a visible lip-sync slip. The timeline.json still
reports the exact (wrong) duration.

**Suggested improvement:** Snap src_in/src_out to the 1/fps grid, cut video by frame index and pad or trim each segment's
audio to exactly frames/fps (the session's cut_exact.py does this), and fail if the output's video and audio durations
differ by more than one frame. video-storyboard could write frame-snapped EDL times in the first place.

**Principle:** When two streams are cut separately and concatenated, each piece must be cut to the same quantised
length, or the per-cut rounding error accumulates into drift.
