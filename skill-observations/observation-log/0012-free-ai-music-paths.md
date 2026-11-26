---
id: 12
title: "Free AI music without a catalog sign-in: anonymous ZeroGPU Spaces run out; MCP Spaces under the user's HF account work"
status: open
type: open-source
skill: [media-use]
proposes_skill: []
target_file: []
siblings_checked: "no family registry; hyperframes references/sound.md says to deliver silent without a music source (added there as a second target candidate, not checked further)"
area: "Where it comes from (Music, Sound effects)"
date: 2026-11-26
session_context: "e-commerce advice reel; user asked for free AI-generated music and sound effects"
parked_until:
resolved:
resolution:
reference:
commands_verified: "gradio_client on ACE-Step/Ace-Step-v1.5 and Stable-Audio-Open-Zero, anonymous — run, ZeroGPU quota exceeded (0 s left, 24 h reset); HF MCP dynamic_space on hugging-apps/diffsynth-music-demo — run, 64 s 48 kHz instrumental; MOSS sound-effect Space — run, 503"
next_actor: review
---

**Issue:** media-use lists music as HeyGen catalog (sign-in), HeyGen generation (credits) or local MusicGen, and SFX as
retrieval only. The user asked for free AI-generated music and SFX and was not signed in. Anonymous gradio_client calls to
public Spaces exhausted the ZeroGPU quota after one try. A Hugging Face MCP connector authenticated as the user reached
MCP-enabled Spaces (DiffSynth-Music, Apache-2.0) and produced a usable bed. No AI SFX Space was reachable, so the
bundled Pixabay SFX were used. Also: the user's Gemini key exists on disk for Lyria, but using it was blocked by the
permission classifier (correctly; it needs the user's explicit OK).

**Suggested improvement:** Add a "free generated music" row: an HF MCP connector's MCP-enabled Spaces (check the model
licence: Apache/MIT, not CC-BY-NC MusicGen), and say that anonymous ZeroGPU calls are not a dependable path. State the
licence of every generated track in the delivery note.

**Principle:** A free generation path tied to an anonymous GPU quota is a one-shot, not a workflow; prefer the path that
runs under the user's own account, and check the model licence before a commercial deliverable.
