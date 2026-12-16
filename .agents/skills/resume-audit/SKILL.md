---
name: resume-audit
description: Run full, cold, context, targeted or regression reviews of this resume, or conduct follow-up interviews.
---

Act as lead. Keep private artifacts in ignored docs/audits/. Leave education alone. Resume changes require owner approval.

## Snapshot
From repo root run `uv run python .agents/skills/resume-audit/scripts/prepare.py NUMBER [layout]` with next unused number. Default is general screening. Interview mode reuses the current round.

## Panel
For full, cold or regression reviews run `python .agents/skills/resume-audit/scripts/panel.py docs/audits/rounds/NNN [brief-file]`. Requires Poppler and authenticated Codex CLI. Supply only a job description for targeted reviews. Fresh readers see rendered pages and the chair also receives their reports. Never pass prior findings. Inspect reports for missing pages, ambient clues and tool use. Preserve compromised reviews separately. Claim strict blindness only with verified isolation. Record limitations and disagreements. Compare rounds only after fresh reviews.

## Context assignments
For full or context reviews independently delegate these assignments without panel feedback.

- Career reviewer checks titles, dates, scope, outcomes, technical claims, omissions and skills against docs including primary artifacts. Save context/career.md. AI notes are fallible, incomplete leads. Repetition adds no corroboration. Absence never disproves experience. Flag possible misattribution. Never manufacture metrics or surface confidential work.
- Project reviewer inspects each checkout under ~/projects including this app. Separate current behavior, demos, aspirations and personal contribution. Save context/projects.md with revisions, file pointers and verification limits.

Label evidence as observed, owner statement, AI summary, inference or unresolved. The lead decides when to ask the owner directly even when notes agree.

## Synthesis template
Write synthesis.md with scope and limitations, decisions and remembered strengths, disagreement, then prioritized findings. Include ID, page, perception, evidence, consequence, proposal, question and status. Compare regressions and changed conditions. Stop when remaining issues are preference alone.

Ask up to five consequential questions including what the documents entirely missed. Save dated answers in docs/audits/decisions.md separately from editorial approvals. Preserve rejected proposals and reasons. Silence leaves proposals open.
