# Audit wording in information-sufficiency pairs

Use this guide for Chinese-language questions in the matched information-sufficiency profile. Its purpose is to guide writing and record batch bias. Retain the existing requirements for quality, witnesses, probes, strategy attempts, revisions and matching. Wording diagnostics never change G, E, J or admission. Ordinary CE, CF and other domains follow their usual procedures.

## Before drafting

1. Freeze the mathematical design first. For a wording comparison, keep the source, assumptions, legal states and relationships, target set, shortcut, correction, grading rules and probes fixed. Version the public text and reference separately and obtain fresh receipts. Keep both versions of the same root in one split.
2. Choose a realistic form of record for each pair. Express constraints through observable facts where possible. One pair might contrast a shared record of a draw with separate draws with replacement. If two events may occur together, make that clear. Avoid always describing one arm abstractly as allowing free combinations while explaining the other through a story. Use schedules, invoices or written rules as appropriate. Never add irrelevant material to balance word counts or omit conditions that determine feasibility.
3. Within each pair, keep the perspective, opening, requested output and tone as similar as possible. Vary only the necessary conditions. Across pairs, vary settings and syntax. Where they carry genuine meaning, use cues such as “any one,” “choose freely,” “arbitrary” and “regardless” in shared facts or questions across both arms and both uniqueness classes. Elsewhere use concrete events or rules to express the same meaning. Avoid habitual phrases tied to one arm and forced keyword insertion.
4. Give the author a card without answer or judgment fields. During review, temporarily mask the numerical inputs. Check whether the tone, final sentence or template alone reveals the arm. Investigate concentrated or ambiguous wording and, if necessary, revise under the same design before freezing it. Never use student test results to select questions retrospectively.

## Batch checks

Run checks at author submission and after final review. Pass a JSON array with one record per question to `diagnose` in [pair_wording.py](../scripts/pair_wording.py). Include `code`, `arm`, `prompt` and `values`. Use `positive` or `control` for the arm and a deduplicated list of canonical numeric strings for `values`. When each root has one pair, `code` identifies the root by default. For multiple pairs from one source, include a consistent `root`. Extract wording features only from public questions. Keep the cue lists out of blind solving and anonymous grading.

- **Original rule.** Use the four literal Chinese terms in `BASE` in the script. Any occurrence predicts control membership and a nonunique result. Absence predicts positive membership and a unique result. Count each question once. Report cue hits and the success of both predictions by arm and by answer class. A reversed prediction may also be informative. These figures do not measure whole-answer correctness.
- **Expanded rule.** Repeat with the fixed `WIDE` list to detect simple synonym substitution. Report the distribution of each term. Extract contiguous runs of two to four Chinese characters and rank them by absolute difference in question-level prevalence between classes. Inspect arm and uniqueness separately. Return to the original problems to determine whether the meaning requires the observed wording.
- **Leave one root out.** Exclude every problem from the held-out root. Compute the prevalence of each phrase in the remaining questions in each class. For each held-out question, sum the prevalence differences for the phrases present. A positive score predicts the control arm or a nonunique answer. A negative score predicts the positive arm or a unique answer. Count ties and untestable cases separately. This probes one frequency rule. It cannot establish student difficulty or justify choosing a version.
- **Investigate concentration.** Locate the affected pairs and check for a mathematical reason. Review the legal cases, number of results and lengths descriptively without forcing equality. Apply the original revision budget, rebind changed versions and repeat isolated blind solving and anonymous whole-answer grading. Keep the initial distribution and reasons for changes. Check expanded terms and phrases even when none of the original cues occur.

Run the Chinese wording diagnostic on a local file from the repository root.

```sh
python -B -X utf8 skills/caps-problem-setter/scripts/pair_wording.py tasks.json
```

The original term list was proposed after inspecting V1. Later batches reflect targeted optimization. Compare versions with the same list and avoid claims about generalization to unseen problems. The English descriptions in this guide explain the checks. The script evaluates Chinese text with its original Chinese vocabulary.
