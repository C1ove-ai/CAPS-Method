# Conditional Fuzzing

## Bind the direct parent

Recover the accepted parent ID, exact version, question, reference answer, operation and receipt. Read one successful step as a rule with an applicability condition. Ask which nearby case would make blind reuse of that step fail.

The runner provides `parent_fp`. Echo it exactly for every slot. Each sibling begins from that same parent. If all that remains is a draft or a relation label, recover the missing record before claiming an observed transfer.

## Write the intervention before the question

| Field | What to freeze |
| --- | --- |
| `operation` | The parent decision that still matters |
| `old`, `new` | The precise old and new values of one semantic condition |
| `linked` | Any unavoidable dependent edits and why each follows, or "none" |
| `protect` | Every material fact, convention and output obligation that must stay fixed |
| `parent_step` | The successful step and the condition that made it valid |
| `transfer`, `correction` | Concrete wrong reuse and the proposed correction under the edit |
| `focus` | A neutral label for the same field, case and units on both sides |
| `relation`, `prediction` | One primary relation and a claim that separate extractions can falsify |
| `rubric` | Complete success criteria including evidence and boundary cases |

For the mats, a suitable focus is “outside tape length in metres”. Putting “the new 52 m length” in the focus reveals the prediction to the extractor. A suitable prediction is “length rises from 48 m to 52 m”. A prediction that the edit “may affect the perimeter” cannot fail.

## Choose one primary relation

| Relation | Example of a checkable claim | Reject when |
| --- | --- | --- |
| `change` | Moving the second mat up by 4 m changes the length from 48 to 52 m. | Only the explanation changes, or the observed value misses the prediction. |
| `invariance` | Moving it up by 1 m leaves the full 5 m seam and the 48 m total intact. A shortcut that subtracts 1 m from the seam now overreacts. | Both attempts give a complete correct answer, even if the predicted equality holds. |
| `reasoning` | A length-only request becomes a request for length and a proof that every exposed segment is counted once. | The extra proof was volunteered, or the earlier task already required it. |
| `determinacy` | Replacing the fixed offset by an unknown offset in {0, 4} changes a unique length into two possible lengths, 48 and 52 m. | The witnesses violate the givens, or two distinct layouts give the same requested length. |

For determinacy, distinguish a unique answer, multiple feasible answers, insufficient supplied evidence and incompatible constraints. State what object is being classified. Give witnesses for alternatives, an exclusion argument for uniqueness, or a contradiction for infeasibility. Do not silently change the meaning of feasibility between tasks.

## Audit the edit

Read both public questions clause by clause. Classify each difference as the intended edit, an inevitable linked change, or an unexplained second intervention. Changing “at least three” to “more than three” does not authorize changing the denominator from all registered people to attendees. A correct answer to that altered question still fails fidelity.

Solve the new question from scratch. In separate contexts, extract the value, evidence, feasibility status and explicit obligations for the frozen focus from each answer. Compare only after both extractions are recorded. Record other effects separately. If the parent and child differ in an unexpected way, preserve the failed prediction.

On a repair, return to the parent and reapply the original intervention. Keep the parent fingerprint, focus and prediction fixed. A new hypothesis gets a new plan. If the parent itself changes, reverify it before starting any child from the revised version.
