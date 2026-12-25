# Capability Expansion

## Recover the source decision

Work backward from a required result to one inference the solver actually has to make. Identify what was convenient about the original setting. State the shortcut precisely enough to run it on both problems.

A source asks for the perimeter of a rectangle. Adding its four sides works because every side is exposed. The transferable step is computing lengths of boundary segments. Joining two rectangles makes exposure a decision. Handing the sum of their perimeters to the student would remove part of the retained reasoning.

Use two checks before investing in a draft.

- **Dependency.** Remove the retained inference. If the new problem can still be solved without it, change what is given or what must be justified.
- **Necessity.** Apply the shortcut on the chosen instance. If it still satisfies the whole rubric, find a counterexample within the design constraints or retire the design.

## Plan the group

Design all requested siblings for this source before writing the first public problem. First choose a feasible instance and work out the result. Then decide which givens to reveal. Write one short row per candidate with its unknown, retained inference, decision, likely error and required evidence.

The available directions help distribute coverage. They do not prescribe a solution algorithm.

| Direction | Design question |
| --- | --- |
| Representation and modeling | Which observable must be translated into a different representation? |
| Evidence sufficiency | Can two compatible cases force different answers? |
| Strategy selection and decomposition | When would a locally attractive action fail globally? |
| Constraint composition | Which restrictions interact, and what would checking them separately miss? |
| Construction and refutation | What witness establishes feasibility or disproves a claim? |
| Error diagnosis | Which inference first becomes invalid, and how can the result be repaired? |
| Conditional updates | What must be recomputed after an observation changes? |
| Transfer and generalization | Which step extends to a wider class, and under what condition? |

Drop story, numbers and direction names when comparing siblings. Two inverse problems that both enumerate identical feasible states are likely duplicates. Recovering all feasible states, proving the cheapest construction and finding a counterexample to a proposed rule impose different obligations. Let a new source suggest its own decisions. Avoid a common second half into which every source merely contributes numbers.

## Freeze the design

The `ce_plan` response contains one item for every requested slot. The following card illustrates the level of detail. In a real run use the exact slot IDs in the packet.

```json
{
  "id": "1",
  "operation": "Sum rectangle perimeters, then decide which side segments are exposed when a 9 by 7 mat touches an 8 by 5 mat on the right with aligned bottoms.",
  "shortcut": "Count every edge of each original rectangle.",
  "correction": "Remove both copies of every internal seam.",
  "divergence": "Classify the right edge of the left mat at height 2.",
  "protect": "Same dimensions, alignment, points and units for both attempts.",
  "positive": "Is the left edge at height 2 exposed?",
  "negative": "Is the right edge of the left mat at height 2 exposed?",
  "rubric": "Identify both points, justify the seam length and compute 48 m with units."
}
```

Check probes on the same background. One must be true and the other false. They can test locations, predicates, exceptions or required intermediate results. Make both observable in the requested answer. A bare numerical answer rarely identifies why a strategy failed.

## Draft and challenge

1. Write a question a new solver can answer without access to the source. Include every material fact, convention, precision rule and proof obligation the rubric uses.
2. Produce two complete submissions with equal information, units and non-target steps. An intentionally incomplete submission creates a spurious difference.
3. In `check`, give an independent calculation, boundary case or proof and state its scope. A finite check can refute a universal claim. It cannot by itself prove one over an unbounded domain.
4. Compare the drafts with the frozen first divergence. If an earlier arithmetic error already determines the outcome, repair the pair and repeat verification. If the source operation has disappeared, return to design.

Keep the strategy names, probes, intended failure, source identity and reviewer feedback out of the public question.
