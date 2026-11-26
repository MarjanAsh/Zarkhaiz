---
id: 5
title: "video-pipeline-doctor reports plugin-installed custom skills as missing (false FAIL)"
status: open
type: open-source
skill: [video-pipeline-doctor]
proposes_skill: []
target_file: ["~/.video-pipeline/scripts/doctor.sh"]
siblings_checked: "no family registry; only doctor.sh checks skill presence, other video-* skills do not (assumed)"
area: "doctor.sh skill presence check"
date: 2026-11-26
session_context: "e-commerce advice reel, toolchain check (video/ecommerce-reel)"
parked_until:
resolved:
resolution:
reference:
commands_verified: "zsh ~/.video-pipeline/scripts/doctor.sh — run, FAIL missing for video-pipeline-doctor, video-transcribe, video-export-qa while all three loaded fine as plugin skills (plugin:skill names) in the same session"
next_actor: review
---

**Issue:** doctor.sh only looks for skills under ~/.claude/skills/. Three custom skills are installed as plugins
(listed as video-pipeline-doctor:video-pipeline-doctor etc.) and loaded fine, yet the report shows 3 FAILs with a
"restore from backup" fix. A reader following the report would reinstall working skills.

**Suggested improvement:** Also search the plugin skill locations (or ask Claude Code's skill listing) before reporting
FAIL; report "installed as plugin" as OK.

**Principle:** A health check must look everywhere the thing can legitimately live; a false FAIL with a repair command
is worse than no check.
