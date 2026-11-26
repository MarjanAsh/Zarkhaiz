---
id: 13
title: "Video projects inside a git repo commit footage stills: QA, snapshot and cutout frames are not ignored by default"
status: open
type: open-source
skill: [video-export-qa, video-pipeline-doctor]
proposes_skill: []
target_file: ["~/.video-pipeline/scripts/init_project.sh"]
siblings_checked: "no family registry; video-export-qa writes work/logs/qa/*.jpg (added); init_project.sh creates the folders (target_file); hyperframes snapshots go to the HF project's .hyperframes/ (covered by the same ignore set)"
area: "init_project.sh folder setup; video-export-qa section 1 outputs"
date: 2026-11-26
session_context: "e-commerce reel preview v002 in a PUBLIC repo; a local commit picked up 189 QA frame grabs of the user's footage (amended before any push)"
parked_until:
resolved:
resolution:
reference:
commands_verified: "git show --name-only HEAD | grep jpg — run, 189 frames under work/logs/qa before the amend, 0 after"
next_actor: review
---

**Issue:** The user's rule is that private footage is never uploaded, and this project lives in a public git repo. The
project .gitignore (hand-written this session) covered raw footage, renders and wavs but not the QA script's frame grabs
(work/logs/qa/**.jpg), so a routine `git add` of the project folder staged 189 stills of the footage. It was caught by
checking the commit and amended before any push.

**Suggested improvement:** init_project.sh should write a .gitignore when the project sits inside a git repo, covering
raw footage, reference, export, work/renders, work/previews, work/logs/qa images, cutouts, HyperFrames project assets
and .hyperframes snapshots. video-export-qa should say its frames are private footage.

**Principle:** Any tool that writes derived frames of private media must put them where version control ignores them by
default; relying on each session's hand-written ignore file leaks the first time one path is missed.
