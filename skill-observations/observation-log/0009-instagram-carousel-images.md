---
id: 9
title: "Instagram image carousels cannot be fetched with yt-dlp; reading them in the built-in browser works without login"
status: open
type: open-source
skill: [video-reference-style]
proposes_skill: []
target_file: []
siblings_checked: "no family registry; reverse-any-video also takes reference URLs but only video (excluded, assumed)"
area: "Inputs (URLs)"
date: 2026-11-26
session_context: "e-commerce advice reel, B-roll reference was an Instagram carousel post"
parked_until:
resolved:
resolution:
reference:
commands_verified: "yt-dlp -J --ignore-no-formats-error <carousel> — run, 6 of 7 entries image-only with no formats or thumbnails; built-in browser — run, all 7 slides readable after closing the sign-up dialog"
next_actor: review
---

**Issue:** The skill only covers reels (yt-dlp into reference/). A carousel post of images gives "No video formats
found" per slide and no image URLs. The slides were read by opening the post in the built-in browser (no sign-in;
close the sign-up popup, step with the next arrow, zoom on the image region).

**Suggested improvement:** Add a "Carousels and image posts" line: view in the built-in browser, note each slide's
layout/typography, and ask before downloading the images.

**Principle:** A reference-gathering step should name a path for every media type the user can hand over, not just video.
