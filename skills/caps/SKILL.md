---
name: caps
description: Coordinate a local CAPS agent.py session, route isolated review packets, resume a run, verify decisions and export accepted training rows.
---

# CAPS session coordinator

Use the [CAPS problem-setting Skill](../caps-problem-setter/SKILL.md) for the method and the [original evidence record](../caps-problem-setter/references/run-record.md) for handoffs. This entry covers the optional Python runner for ordinary CE and CF. Use the original Skill directly for author-led work, verified parent imports, source-first checks and matched controls.

The problem-setting Skill plans eight parents per source and eight children per admitted parent by default for a full batch. The runner starts with one of each for a small trial. Use `--parents 8 --children 8` to request the full batch or `--children 0` for CE only. A number is a target. Report the actual accepted count.

## Start and route

1. Freeze the sources, family splits, permitted materials, requested counts and revision budget. Start at the repository root with `python agent.py init demo 1 --output runs/agent`. See [Handoffs](references/handoffs.md) for custom sources, holdout inputs and field types.
2. Read the file named by `request`. Give a fresh worker only that packet. Keep the rest of the session, including these guides, out of its context. If independent grading is unavailable, preserve the pending packet. An author cannot certify a blind solution after reading the reference.
3. Submit the response with `python agent.py step runs/agent --reply reply.json`. Continue until the command returns `summary`. Omit `--reply` to recover the current request. Keep the same checkout for the entire session.

## Review decisions

| Task | Coordinator reference |
| --- | --- |
| Plan diverse parents and freeze the paired attempts | [CE design](references/expansion.md) |
| Plan a single intervention and predict its effect | [CF design](references/conditional-fuzzing.md) |
| Decide whether evidence supports admission or repair | [Verification](references/verification.md) |
| Check finance, medical evidence, mathematics, law or code | [Domain checks](references/domains.md) |
| Follow a complete session and three rejection cases | [Worked family](references/worked-family.md) |

Run `python skills/caps/scripts/rehearse.py` for a scripted demonstration through the real session runner. The exercise makes no model calls.

## Close the session

Replay with `python agent.py step runs/agent --replay`. Report first drafts, revisions, accepted parents and children, technical failures and unfilled slots separately. Cases with no admitted parent have no child attempts.

Share only `public.jsonl` with solvers. Keep evidence with the curator. Use `python export.py runs/agent runs/train.jsonl` for training. Only admitted descendants of explicit training roots are eligible. The demo exports zero rows.
