---
id: 7
title: "A new character master and a 3D model were approved and built without measuring them against the original references"
status: open
type: open-source
skill: []
proposes_skill: [character-animation-from-stills]
target_file: []
siblings_checked: "no skill-families.md registry in this workspace; target is a proposed skill with no siblings — none"
area: "Identity check before any character rebuild or new master"
date: 2026-12-01
session_context: "3D rebuild of the mascot; the user's review said the face is distorted and the proportions changed (mascot/model3d/README.md, 'Rebuild brief', Step 1)"
parked_until:
resolved:
resolution:
reference: "mascot/model3d/README.md ('Step 1 done: likeness comparison'); mascot/model3d/likeness/faces_compare.jpg"
commands_verified: "run — silhouette measurement script (heads tall, head width, belly width) on 6 images, table in the README"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The v2 master (approved from a contact sheet) had a head about 12 % smaller against the body than the
original mascot, and the single-image-to-3D model built from it lost the face (cheeks, beard, eyes, hair volume). Both
were only checked against the previous step (the v2 master), never against the client's original references, so the
drift added up step by step until the user called it a different person. A measured comparison took minutes.

**Suggested improvement:** In the proposed skill, add an identity gate before any new master, model or batch: a fixed
face strip (originals next to the candidate at the same scale) and a small measurement table (heads tall, head width,
torso width) against the ORIGINAL references, with a tolerance. Also note that single-image-to-3D of a photoreal face
with glasses and a beard gives painted eyes and fused fingers: use a rigged base with a real face for anything that
must act.

**Principle:** Compare every generation step with the original source of truth, not with the previous step; drift
that is invisible step to step is obvious against the original.
