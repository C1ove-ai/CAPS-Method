# Design distinct parents from one source

Start at [CE step 1](../SKILL.md). **Describe what students must solve across the group before drafting each problem independently.** Several parents may retain the same relationship. Vary the direction from which students approach it, what they can observe, the actions they can take and the evidence they must produce.

## 1. Find a reusable inference

Write one line connecting the givens to an intermediate fact students must derive and then to the decision it supports. Retain an inference that affects the answer. Identify what makes the original solution easy. The starting state may be fully known, the observations may have a one-to-one correspondence, objects may be independent, the order may be fixed or a single calculation may suffice. Each convenience suggests a possible starting point.

Suppose every station simultaneously takes the maximum of its own value and those of its left and right neighbors. After several rounds, the value at a station depends on **which initial stations can influence it**. Retain the reasoning needed to recover this range. Give students the update rule and have them infer the range. If the original task supplied all windows and their maxima, consider revealing readings at only a few times.

## 2. Allocate different unknowns and decisions

Write short cards for the requested slots together. Defer full question wording. The eight default directions are representation and modeling, evidence sufficiency, strategy selection and decomposition, constraint composition, construction and refutation, error diagnosis, conditional updates, and transfer and generalization. Honor the requested directions and counts. Tie each direction to a concrete object and action. Use one line per slot in the capability card or ledger.

```text
Retained step | Changed premise | Student decision | Case the shortcut misses | Required evidence
```

After assigning one problem to a relationship, start the next from an unused relationship between knowns and unknowns. If several designs all compute six readings, filter them by two conditions, intersect the results and count, use that process once even if the conditions differ. Hide a known quantity in another design or turn a calculation into a choice the student must make. Choose and combine the following possibilities as the source warrants.

| What can vary | What the author constructs first | What students must deliver |
| --- | --- | --- |
| Inputs and observations | Multiple valid starting states with the same observations and at least two different effects on the target | Recover all possible results, exhibit witnesses and prove completeness |
| Choices and costs | Two actions with trade-offs in cost and reach, a feasible plan and an attainable lower bound | Select a time, place or order and prove optimality |
| Local facts and a global claim | A pair of instances with identical local records and different global conclusions, plus a reason smaller instances cannot work | Refute the claim, construct a smallest instance and prove minimality |
| Correct reasoning and a flawed step | A valid derivation with a concrete counterexample to an error inserted at its decisive inference | Identify the first error, give the counterexample and derive the correct conclusion |
| Original and new information | A fact that affects some dependency paths and leaves others intact | Identify the conclusions that hold or reverse, recompute them and explain |
| A special case and a general rule | A change of object or scope with a known boundary between validity and failure | Prove a necessary and sufficient condition or a general formula |

When extending a group, first list the decisions and final steps already used in the existing solutions. Find other starting points for the remaining slots. If students can bypass the intended inference, change the objective or available evidence. For instance, a problem intended to require a cycle of final digits may admit a solution by factor pairing alone.

## 3. Work backward from the required evidence

1. **Construct cases that support the conclusion.** Fix the universe of objects, time range, feasible states and exceptions. Distinguish established facts, explicitly false claims and missing information. Plan how the proof covers every case before picking concrete values. For optimization, provide both an attainable solution and an argument excluding better ones. For diagnosis, find a specific input that invalidates the faulty step.
2. **Choose what to disclose.** For an inverse problem, give only the shared observations and retain every feasible completion. State explicitly when a list is exhaustive. Resolve references, inclusion of the subject, time boundaries and exceptions in the question. Ask explicitly for required proofs and leave intermediate conclusions for students to derive. Use only the givens and their consequences in the answer.
3. **Draft each question from its own card.** Save all cards and freeze strategies and probes for each problem under the CE procedure. Give each writer the shared source relationship, their own card and necessary constraints. Keep the first finished problem and answer out of later assignments. Each public question must stand alone. If `source-first` applies, verify the source solutions within its declared scope first.
4. **Return to unused relationships when evidence runs out.** Add designs within budget. Record a new version when the primary operation changes. Leave a slot empty when attempts are exhausted. Every parent directly inherits the same source and split. Requests to change only numbers, names or local conditions can be treated as explicit calibration tasks. CF still starts from an admitted direct parent.

## Three problems from a single propagation rule

These abbreviated design cards come from a drafting exercise. Each requires students to derive the range of influence. The three targets concern past starting conditions, available interventions and the limits of observation.

| ID | Changed premise | Student decision | What the shortcut misses | Evidence built into the design |
| --- | --- | --- | --- | --- |
| T2 | Only readings at four stations after round 2 survive | All possible times at which a station first displays 15 | A 16 arriving earlier or simultaneously masks 15 | Starting states realizing rounds 4 through 7 and a tie, plus a proof that 15 may never appear |
| T3 | Displays can be changed at a cost at two specified times | When and where to intervene to eliminate all zeros at minimum cost | Choosing the cheapest individual action ignores propagation distance | Gaps of lengths 3, 8 and 13, separate lower bounds and a feasible plan costing 21 |
| T5 | Records preserve labels and counts but lose their correspondence | Whether the first two rounds determine the number of distinct labels left in round 3 | A single arrangement cannot settle all compatible cases | Two nine-station arrangements with the same first two records but three versus two labels in round 3, then an argument excluding smaller rings |

The same approach applies to rule-based problems. C3 hides the triggering event, list coverage and exception on separate fee cards. Students design a questioning strategy. C5 reveals only pairwise counts for three facts. Students must construct a smallest ledger with matching counts and different outcomes under the rule. Both require deciding whether all three facts apply to the same person.

## Brief for the writer

> Write one design per slot using the given source relationship. Identify the step the student must recover, the premise that changes, the new decision, the case the shortcut misses and the evidence the answer must give. Let each existing design keep its ending. Approach the remaining slots through different relationships between knowns and unknowns. Construct complete cases and supporting proofs before choosing the public givens. Save the group, then write each question and reference independently. Do not use the first draft as the template for the others. Disclose only what the student needs for this problem.

Keep the ordinary G, E and J checks. The experimental mixing of groups, pair statistics and study-specific thresholds apply only to that study.
