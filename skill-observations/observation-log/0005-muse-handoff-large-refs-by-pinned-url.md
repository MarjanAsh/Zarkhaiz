---
id: 5
title: "muse-reference-handoff: the MCP path cannot carry real-size reference images; the working path is HTTP jobs with commit-pinned URLs"
status: open
type: open-source
skill: [muse-reference-handoff]
proposes_skill: []
target_file: []
siblings_checked: "no skill-families.md registry in this workspace; no other installed skill drives the Muse/Codex bridge — none"
area: "Steps 2-3 (how reference bytes reach the worker) and the route list"
date: 2026-12-01
session_context: "A-pose turnaround images of the v2 mascot for image-to-3D (mascot/model3d/gen_views.py, README.md 'Tools on the Mac')"
parked_until:
resolved:
resolution:
reference: "mascot/model3d/gen_views.py (docstring and RAW comment); mascot/anim/raw_v2/NOTES.md ('Route used')"
commands_verified: "run — MCP codex job with URL refs replied 'NO_REFS No shell tool is available'; run — HTTP jobs with branch raw URLs got curl 404 right after a push (3 jobs); run — the same jobs with commit-id raw URLs downloaded fine"
next_actor:
use_evidence:
escalated:
---

**Issue:** The skill sends references as base64 inside `muse_submit_task`. For 1-3 MB PNG references that means the
agent must emit megabytes of base64 in its own tool arguments, which it cannot do; outputs come back the same way
through `muse_download_asset_chunk`. The `codex` route has no shell, so it also cannot fetch references from URLs
(reply "NO_REFS No shell tool is available"). The path that worked was the bridge's HTTP jobs route with the
references as raw GitHub URLs, verified by sha256 in the reply. Branch-name raw URLs returned 404 to the worker right
after a push (CDN cache) while the same file by commit id was served at once.

**Suggested improvement:** In step 3, add a size rule: references above a few hundred KB never go through MCP
arguments; use the HTTP jobs route with immutable (commit-id) URLs and require each sha256 in the reply. Add a route
table: `codex` = no shell, cannot fetch URLs; `muse_primary/secondary` = worker_supports_references flag decides.
Note that the HTTP route needs the bridge token header outside the cloud proxy.

**Principle:** Large binary inputs to a remote agent travel by content-pinned URL (commit id or hash), never through
the calling agent's own context, and a mutable URL (branch name) can serve a stale miss right after it changes.
