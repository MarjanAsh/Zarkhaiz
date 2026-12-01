---
id: 8
title: "Hours spent building a rigged character on a parametric base before showing the user one cheap look test; the look was rejected outright"
status: open
type: open-source
skill: []
proposes_skill: [character-animation-from-stills]
target_file: ["CLAUDE.md"]
siblings_checked: "no skill-families.md registry in this workspace; proposed skill and the project instruction file, no siblings — none"
area: "Plan-first rule: what the first checkpoint must show"
date: 2026-12-01
session_context: "Rigged 3D rebuild of the mascot (mascot/model3d/README.md, 'User's verdict on v3_002')"
parked_until:
resolved:
resolution:
reference: "mascot/model3d/README.md ('Step 2 done', 'v3_002', 'User's verdict on v3_002'); mascot/model3d/rig/sheet/compare_v002.jpg"
commands_verified: none
next_actor: review
use_evidence:
escalated:
---

**Issue:** The plan (rigged MakeHuman-type base, fitted sliders, projected face) was approved in words, then the whole
model, fit pipeline, hair, beard and two sheet versions were built before the user saw anything. The measurements
matched the originals, but the user rejected the result on sight: it does not look like the polished stylised
character he expects. The very first base render (a bald grey game figure) already showed the art-style gap, and it
was not shown.

**Suggested improvement:** For any new character route, the first deliverable is one cheap look test of the route's
raw output beside the target image, sent within the first few tool calls, with the plain question "is this the kind
of look you want?". Measurements of proportions and landmark ratios are a check of likeness, never a substitute for
the user's eye on style. State in the plan what the route's ceiling looks like (show an example), not only its steps.

**Principle:** Approval of a method in words is not approval of its look; show the cheapest real sample of the look
before investing in the method.
