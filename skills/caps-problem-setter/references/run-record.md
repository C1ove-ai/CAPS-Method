# Run record for one problem family

Use the **Agent workflow** by default. When explicitly using the [API workflow](../../../README.md), run ordinary CE and CF through `api.py` at the repository root. Each role receives a fresh system message and user message. Trace requests and responses in `calls.sqlite`. The `records` directory holds decisions by slot and version. Maintain separate records for the two workflows. Identify which findings came from model review, program execution and human review.

Continue the existing batch ledger or open a record for the new family. Use versioned paths, database keys or content hashes to link the evidence below. Freeze each entry before the drafting or grading step that depends on it. A new worker should be able to distinguish the original prediction from the observed outcome.

| When | What to record | Condition for proceeding |
| --- | --- | --- |
| Intake | Root ID, version or fingerprint, split, public materials, format, difficulty, counts, duplicate and holdout indexes, generation and revision limits, strategy-pair search limit and budget spent | Determine whether to deliver designs, admitted problems or training records. Resume only when the existing ledger matches the current inputs. |
| Ordinary CE planning | Follow the [authoring procedure](independent-ce.md). Record the common inference for each root and the full set of short designs. Include each changed premise, knowns, unknowns, decision, shortcut failure and required evidence. Identify the author, version and revision reason. Separate author decisions from program checks. | Freeze the entire group. Give each writer only the current card, source relationship and necessary constraints. When resuming, check frozen designs and decisions already used for this root. |
| CE design | Capability card, verified source evidence references, assumption supporting the shortcut, primary operation, observable divergence, positive and negative probes, protected facts outside the target and complete rubric | Drafting may overlap independent source verification. Leave the source approval field empty until verification finishes. |
| [Matched pairs](capability-pairs.md) | Common root version, pair ID, plan fingerprint, operation, conditions in each arm, protected facts, shortcut, correction, probes and proofs. Bind each arm separately to its question, reference, anonymous attempts, blind solution and decisions. | Record G/E/J separately for each arm. Check shortcut validity in the control. Preserve failures and untested cases. Count the pair only when both arms and all matching criteria pass. |
| CE decision | Parent ID and version, fingerprints of the question and target, blind solution, duplicate and holdout results, both strategies' source and parent submissions, whole-answer grades, gold and observed probe values, isolation evidence and G/E/J | Freeze a child intervention only after admitting this exact version of the parent. |
| CF design | Child slot, parent admission receipt, old and new values, necessary linked edits, protected facts, primary relation, field or subcase, testable prediction, successful parent step and expected transfer error | Every version starts from this direct parent and the frozen plan. |
| CF decision | Fingerprints of the new question and target, blind solution, separately extracted parent and child states, actual protected values, both strategies' submissions and grades on each side, G/Q/F/D/L/J and evidence for each | On rejection, identify the exact field, passage or counterexample. Choose the frozen point from which to revise. |
| Interruption or completion | Actions completed, requests, tools and versions, remaining budget, outstanding responses, first judgments, revisions, regrades, current state and next action | Report untested cases, substantive rejections, technical holds and admissions separately. Track revisions by version even when the public text is unchanged. |

The [worked development run](worked-family.md) shows both public questions, the prediction frozen before the edit, the behavior of both strategies and the final decisions.

Only for roots in the [source-first scope](ce-preflight.md), save both source solutions, evidence for the simplifying premise, the original-condition control, the single-change control and verification fingerprints before drafting the parent. A changed plan fingerprint requires fresh verification. Count each strategy attempt against the original limit.

## Assign ordinary CE work

Give the designer the current root materials and scope. Give the writer one design and its frozen verification requirements. Count design-only outputs separately. For complete parents, distinguish the draft, author checks, independent blind solution, first judgment, revisions and final admission.

An anonymous grader receives only the public question and shuffled submissions. The probe reviewer also receives the probe statements. Neither sees the expected winner. Record whether contexts were isolated and which steps shared a model or source solution. Keep earlier versions intact and attach new judgments to their actual versions.

## Map the original roles to tasks

See the [API roles and fields](../../../caps/prompts.py) for the released interface. The table preserves the original division of work. An agent may use a program, check the materials directly or arrange an isolated review. Give the blind solver a fresh context containing only the public inputs. Switching roles in a conversation that has already seen the answer cannot establish blindness. Record the actual models, contexts, checkers and shared dependencies.

| Original roles | Work and outputs |
| --- | --- |
| `analyse / source / ce / rank` | Verify the source solution and assumptions privately. Propose several testable decisions and compare them with existing directions. Send the capability card or selected design to the writer. Keep source evidence available for verification. |
| `parent / inherit` | Independently draft a self-contained parent. Verify that the retained source inference remains necessary and that the question explicitly requests the new obligation. |
| `cf / rank / child / fidelity` | Compare interventions and freeze the chosen plan. Draft the child field by field and review semantic differences. Record candidates, actual changes and reasons for rejection. |
| `blind / state / quality / adjudicate / relation` | Give a blind solver one public problem. Give a state extractor only its own question, answer and neutral focus. Withhold labels, predictions and the opposite answer. Check full quality before testing the frozen relation. Resolve disputes with a separate review of the original question and anonymous submissions. |
| `pair / grade / probes / isolate` | Produce genuine paired submissions. Grade each full answer anonymously, then identify the first divergence. For CE, also extract the two probe observations. Withhold the expected outcome from graders. |

## Two false positives to avoid

- **Both probes pass but the answer is incomplete.** A mathematics problem asks for all valid positions. An answer explicitly claiming that the complete set is `{4}` correctly classifies positions 4 and 12 but misses 20. Fail the whole answer. A single example that makes no completeness claim would leave the second observation unknown. Keep separate evidence for blind solving, isolation and admission.
- **A solvable child changes the wrong condition.** The plan allows replacing “at least three” with “more than three.” The draft also changes the denominator from “all registrants” to “actual attendees.” Quote that undeclared change and fail F even if the new reference is correct. Return to the original parent, reapply the authorized edit and repeat blind solving and verification on the new version within the remaining budget.
