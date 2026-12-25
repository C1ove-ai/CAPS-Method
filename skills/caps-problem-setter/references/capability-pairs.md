# Matched capability pairs

Select `profile: capability-pair` when a request calls for positive examples and matched controls for the same capability or an experiment in witness-based selection. A request might ask for one pair of information-sufficiency problems from each of 20 training sources. Both problems in a pair come directly from one root. The specified shortcut fails in the positive arm and remains valid in the control arm. Deliver two standalone problems per pair. This profile covers CE and research controls. It does not automatically start CF, source-first checks or training.

## From selection to delivery

1. Choose a verified source from a permitted root split. Record its version, ID, question hash and how the reference answer can be checked. Before drafting, register the operation's applicability conditions, positive and negative examples, requested counts, matching criteria, strategy attempts per pair, revision limit, screening indexes, review scope and costs. Keep both arms in the same split. An unverified source cannot serve as the basis for a control.
2. Prepare a [group design card](sibling-generation.md) with the shared source reasoning, target decision, executable shortcut and correction, first divergence, protected facts, changed evidence, complete grading criteria and one true and one false probe for each arm. Construct the mathematical evidence for both arms first. Explain why the correction is necessary in one and why the shortcut still constitutes a valid proof in the other. Use [freeze](../scripts/capability_pairs.py) to compute the fingerprint and save a versioned snapshot before drafting. Source verification may proceed in parallel. Count a shared source solution once.
3. Use the same authoring process, similar lengths and identical output requirements for both questions and their references. A common setting can help control other variables. Each question must stand alone without revealing the other problem, strategy identities, answer or internal fields. Changes to a frozen question or reference require fresh blind solving and verification. A new operation or shortcut requires a new design. Count failed slots and revisions.
4. Solve each arm blind in an independent context. Neither solver may see the other arm, the design or the answers. Check both questions for self-containment, correct references and proofs, complete blind solutions, family duplicates and holdout overlap. Run the same two strategies. Preserve references when deduplicating shared source submissions. Shuffle and grade complete submissions anonymously, then read the probes and check attribution. Resolve disputes separately. Preserve full text, fingerprints and initial decisions in the [run record](run-record.md). Leave untested items unscored.
5. Score each predeclared strategy pair in source-shortcut, source-corrected, candidate-shortcut, candidate-corrected order. The **positive arm** must pass G, score `1101`, isolate the operation and show at least one shortcut probe error with both corrected probes right. The **control arm** must pass G, score `1111` and have both strategies answer both probes correctly. Supply affirmative evidence that the shortcut applies. A lucky guess, missing review, unrelated mistake or failure to find a witness cannot establish this. Count a pair only when both arms meet the matching criteria. If multiple strategy pairs are allowed, verify each separately. Report any conflict where another tested strategy pair produces a positive witness on the control.
6. Use [assess](../scripts/capability_pairs.py) to summarize one strategy pair. Record probe readings by index. The string `10` means true then false. Bind the record with `binding = digest([frozen, arm, prompt, reference])`. Count successful matching separately from CE admission. A passing control demonstrates lack of discrimination for that strategy pair only. Store controls in a separate research set outside the CE pool. Keep private evidence out of training messages. Report answer distributions, length differences, untested cases and revisions by arm. Measure student difficulty and transfer in separate experiments.

## Example · Information sufficiency

First read [V3 batch design and structural checks](pair-constraints.md). Record constraints between variables separately from the uniqueness of the target. These diagnostics have no role in individual admission.

Fix the legal states, observation rule and requested property. Ask for every possible result and whether the result is unique. To establish sufficiency, show that all feasible completions yield the same result. To establish insufficiency, provide at least two completions satisfying every observation with different results. When the problem requests the full set, also prove completeness. Probe a feasible and an infeasible result and extract both observations from the complete submissions. Verify that each arm has at least one legal state.

Use both directions of error so that a witness does not become synonymous with an indeterminate answer. A shortcut may silently treat unknown details as identical and miss a possible result. It may also ignore constraints or cancellation and wrongly infer that a change in details changes the target. Hold the value ranges fixed and vary one relationship or coefficient to construct a control. Apply the same quality standards throughout. Check for associations between labels and writing style, length or numerical magnitude.

## Review the batch

For Chinese information-sufficiency pairs, use the [wording audit](pair-wording.md) before drafting. Record the same metrics on the first draft and the delivered version. Wording distributions guide planning and review. Mathematical verification still applies.

Specify only field names and types in blind-solver instructions. Avoid example numbers that could disclose the target. If a target leaks, retain the initial record. Re-solve the entire affected set in fresh contexts, repeat anonymous grading and use the new receipts for that set. Deduplicate counts by question ID.

Before scaling up, report unique and nonunique outcomes, legal states per problem, distinct target values, question lengths and solution lengths for each arm. Check whether wording gives away the arm, especially the quantifiers in the original Chinese cue list. If a phrase concentrates in one arm, vary the narrative and correspondences, distribute value counts across groups and test on new roots. Changes to frozen wording still require full verification. Batch diagnostics do not retroactively change individual admissions.

Use the [run record](run-record.md) to review anonymous grades, legal states, control validity and differences between groups.

Run the following command from the repository root.

```sh
python -B -X utf8 -m unittest discover -s skills/caps-problem-setter/scripts -p "test_*.py"
```

These scripts verify record structure, versions and logic. Blind solutions, semantic review and mathematical verification remain separate checks.
