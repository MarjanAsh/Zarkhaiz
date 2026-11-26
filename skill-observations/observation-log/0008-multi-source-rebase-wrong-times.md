---
id: 8
title: "Documented multi-source caption rebase (filter EDL per source, then merge) gives wrong output times"
status: open
type: open-source
skill: [video-storyboard]
proposes_skill: []
target_file: ["~/.video-pipeline/scripts/captions.py"]
siblings_checked: "no family registry; video-edit also consumes the rebased words (same bug reaches it); video-transcribe documents captions.py group only (excluded)"
area: "Rebase captions to the edit (multi-source note)"
date: 2026-11-26
session_context: "e-commerce advice reel storyboard v001, EDL with 25 segments from 2 clips"
parked_until:
resolved:
resolution:
reference: video/ecommerce-reel/work/storyboards/ecom_reel_edl_v001.json
commands_verified: "read captions.py cmd_rebase — the cumulative output time t sums only the segments in the EDL it is given and the hit test ignores segment source"
next_actor: review
---

**Issue:** cmd_rebase matches a word to a segment by source time only, ignoring `source`, so with an unfiltered
multi-source EDL, words from clip A land in clip B's segments wherever their times overlap. The skill's fix ("run
rebase per source with an EDL filtered to that source, then merge") is also wrong: filtering removes the other source's
segments, so the cumulative output times shift and every word after the first foreign segment is placed too early.
This session worked around it with a source-aware inline rebase.

**Suggested improvement:** Make cmd_rebase source-aware (load words per `source`, match on source + time, sum t over
all segments), and replace the multi-source sentence in the skill with "rebase handles several sources in one run".

**Principle:** A merge step that recomputes positions from a filtered list loses the offsets the full list carried.
