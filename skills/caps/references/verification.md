# Verification and repair

## Keep the two tests separate

**Whole-answer quality** asks whether the question is self-contained and the reference satisfies every explicit requirement. **Strategy evidence** asks whether the chosen decision explains the difference between submissions. A valid question may fail to demonstrate the intended capability.

| Check | Evidence required |
| --- | --- |
| G · general quality | Self-contained wording, correct complete reference, agreement with a valid blind solution, reference accepted by grading, successful duplicate and holdout checks |
| E · expansion | The source supports both strategies. Only the corrected strategy passes the parent. The target decision explains the difference and the probes isolate it. |
| Q · correctness | The child and its answer satisfy all obligations, including any claim of ambiguity or infeasibility. |
| F · fidelity | The child implements the recorded edit and preserves protected facts and the inherited operation. |
| D · discrimination | Both strategies apply on the parent. On the child the transferred step fails at the frozen decision and the correction succeeds. |
| L · relation | The independently extracted states satisfy the original prediction on the same field. |

Admit a parent when G and E hold. Admit a child only from an admitted parent when G, Q, F, D and L all hold. Never substitute a high average for a failed check.

## Blind solve, grade, probe

1. Give the blind solver only the public question. Ask for every requested result and the supporting evidence. A solver who has seen the target cannot provide a blind judgment in the same conversation.
2. Grade both shuffled attempts independently. Either, both or neither can pass. Record each first substantive mistake. Accept equivalent calculations, arguments and units where the rubric permits them.
3. For CE, determine the truth of each shuffled statement independently. Extract what each submission actually asserts. Use `null` for unobservable, including a missing point classification. Absence of support for a false statement is not evidence that the submission denies it.
4. Compare in conceptual order only after grading. Under positive then negative probe order, gold must be `[true, false]`. The correction must match both. The shortcut must contradict at least one known value. No unrelated error may explain the contrast.
5. Check the anonymous grades against the blind solution and the reference. If they conflict, set `dispute` and let a fresh adjudicator recompute the whole problem. Preserve the original judgments. An arbitration cannot make an unfaithful edit or failed probe valid.

A task asks for all solutions, which are {4, 20}. A submission explicitly claims “the complete solution set is {4}”. It supports “4 belongs” and “12 does not belong” but still omits 20. Both probes can agree while the complete answer fails. By contrast, “4 is one solution” leaves membership of 12 unknown. Require both kinds of evidence.

The runner stores a signature in shortcut–correction order across the preceding task and candidate. The first two entries represent a shared certified solution. For CE inspect `review.source_ok` as well, and for CF inspect `review.parent_transfer`. The digits alone do not prove that two independent preceding submissions were collected.

## Diagnose before revising

| Observation | Decision and next step |
| --- | --- |
| The shortcut also passes | No contrast. Identify the missing constraint or a better justified shortcut. Recheck the entire design. |
| Both attempts fail | Recompute from public givens. Check a missing premise, ambiguous language or faulty reference first. |
| Only the correction passes, but a unit error causes the failure | Isolation fails. Align units and all other shared steps before testing again. |
| A probe cannot be read | Preserve the unknown. If the evidence is required, make the task demand it and solve the new version blind. |
| Child answer correct but an unrelated fact changed | F fails. Reapply the frozen edit to the original parent. |
| Two valid extractions refute the declared relation | L fails. Keep the original failure. A new prediction starts a separate design. |
| Duplicate or holdout overlap | Block that candidate. Preserve the root split and its descendants. |
| Missing response, isolation or evidence | Keep the task open or withheld. Do not fabricate a pass or a content rejection. |

In a local session `repair` revises a CE plan within its direction. A CF retry receives the same frozen plan and direct parent. Every new version gets a new blind solution, anonymous grades and review. Stop when the budget is exhausted. Count the empty slot once even when several versions failed.
