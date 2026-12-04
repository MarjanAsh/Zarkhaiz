---
id: 10
title: "video-reference-style: in a cloud session a direct fetch of the reference site is refused; the reference pass has to run through a browsing connector and its timings are clock estimates"
status: open
type: open-source
skill: [video-reference-style]
proposes_skill: []
target_file: []
siblings_checked: "no skill-families.md registry in this workspace; video-storyboard and video-export-qa do not fetch references — none"
area: "Inputs (downloading references with yt-dlp) and step 1 (scripted measurement)"
date: 2026-12-04
session_context: "Top-10 reels of a public Instagram profile as reference for the 'Pehla Order' reel (video/kenai-style-reel/analysis.md, 'How much was verified')"
parked_until:
resolved:
resolution:
reference: "video/kenai-style-reel/analysis.md; video/kenai-style-reel/research/*.json"
commands_verified: "run — a shell command with curl to the Instagram hosts was refused by the permission classifier (Unauthorized Access) and a system message said to use the Muse VPS connector; run — four Muse analysis tasks returned the ranking and per-reel notes; not run — yt-dlp, analyze_reference.py (no local video files)"
next_actor:
use_evidence:
escalated:
---

**Issue:** The skill assumes the reels are files in `reference/` or can be downloaded with yt-dlp, and that
`analyze_reference.py` measures cuts and palette. In the cloud session the direct fetch of the social site was
refused, so no file ever existed. The whole reference pass ran through a connector's logged-out browser, which
could read view counts and watch the reels but not the player's timecode: cut times, shot counts and lengths came
back as clock estimates (about +/- 2-5 s), and two passes were needed (ranking, then timing from the loop restart).

**Suggested improvement:** Add a third input path: "references reachable only through a browsing agent". For it:
state up front that nothing is measured; ask the agent for the ranking and the timing in two separate tasks; ask
two independent agents for the ranking and compare; ask for times from the loop restart; and write a
"How much was verified" block at the top of the analysis. One refused fetch is not retried through mirrors.

**Principle:** When the evidence can only be observed and not measured, say so at the top of the deliverable and
label every number with how it was obtained.
