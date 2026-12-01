---
id: 6
title: "Tool inventory checked only the local machine and the VPS, not the repo's CI secrets and other branches; the user had to point to Modal"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: ["CLAUDE.md"]
siblings_checked: "no skill-families.md registry in this workspace; target is the project instruction file (Rule 1), no skill family — none"
area: "Rule 1 (look at everything installed): what counts as 'installed'"
date: 2026-12-01
session_context: "Image-to-3D for the v2 mascot: free HF quota ran out; I reported Modal as not set up after checking the Mac, the VPS and the connector registry"
parked_until:
resolved:
resolution:
reference: "CLAUDE.md 'GPU work' bullet (added Dec 1); mascot/model3d/README.md 'Correction (user, Dec 1)'"
commands_verified: "run — `gh secret list -R MarjanAsh/Zarkhaiz` showed MODAL_TOKEN_ID / MODAL_TOKEN_SECRET; run — `git branch -r` showed origin/modal-wan22 with a working Modal workflow (fetched only after the user's correction)"
next_actor: review
use_evidence:
escalated:
---

**Issue:** Asked to use Modal, I checked the Mac (CLI, ~/.modal.toml), the VPS (via the bridge) and the MCP
connector registry, found nothing and told the user Modal was not set up. The user corrected me: Modal was connected
through the GitHub repo. The repo had MODAL_TOKEN_ID/SECRET as Actions secrets and another session had already run a
Modal workflow on branch modal-wan22 the day before, visible with one `gh secret list` and one `git fetch --all`.
The session had fetched only its own branch.

**Suggested improvement:** Rule 1 of the project CLAUDE.md lists skills, plugins, connectors and MCP tools. Add the
repository itself: CI secrets and variables (`gh secret list`, `gh variable list`), workflows, and remote branches made
by parallel sessions (`git fetch --all; git branch -r`). A one-line note was added to CLAUDE.md on Dec 1; whether that
is enough or needs a session-start check (a hook that prints secret names and new remote branches) is for the review.

**Principle:** An inventory of available capabilities must include where credentials are actually stored for the
project (CI secrets, other machines, other branches), not only the current machine; "not found here" is a fact about
where you looked.
