<div align="center">

# CAPS

**Capability-oriented Augmentation and Perturbation for Synthetic Supervision**

👍🏻Design for capability. 🎯Generate with purpose. ✔️Verify what each problem demands.

**English**　<a href="README.zh-CN.md"><kbd> 🌐 简体中文 </kbd></a>　<a href="https://huggingface.co/datasets/jerogo/CAPS"><kbd> 🤗 Hugging Face · Dataset ↗ </kbd></a>

</div>

## Why CAPS

**CAPS is a general, capability-oriented framework for generating synthetic training data across domains.** Its central idea is to design problems around the reasoning capabilities we want models to acquire, and explicitly verify that each new problem requires the intended capability.🚀

CAPS builds structured families of problems through two complementary stages. **Capability Expansion (CE)** preserves essential reasoning from a source problem while introducing a new decision the solver must make. **Conditional Fuzzing (CF)** systematically varies individual conditions to explore the boundaries of the acquired reasoning strategy.

Each generated problem undergoes independent verification for correctness and a controlled comparison between solving strategies. We verify that a previously successful shortcut fails precisely where the intended reasoning capability becomes necessary.

We have applied CAPS to **finance, medical evidence, mathematics, law and programming**, completing the full cycle from upstream synthesis through verification and data preparation to downstream post-training and evaluation across **all five domains**. On `Qwen2.5-7B-Instruct`, full-parameter supervised fine-tuning (SFT) alone delivers clear gains in mathematics, finance, medical evidence and law. For programming, on-policy rejection-sampling fine-tuning (RFT) followed by online DAPO-RLVR with execution rewards and adaptive KL regularization likewise delivers strong gains over the base model.

The effectiveness and superiority of the CAPS method have been verified through approximately **70,000 Agent sessions**, over **1,000 Agent executions**, and **1,200,000 model API calls**, using a total of about **20 billion tokens**. This represents the scale of development and validation for the entire project. Reproduction can start from a single source problem😊.

<picture>
  <source media="(max-width: 720px)" srcset="assets/quote-en-mobile.png">
  <img width="860" src="assets/quote-en.png" alt="“Give someone a fish and you feed them for a day. Teach them to fish and you feed them for a lifetime.”   We expect individual datasets to become easier and cheaper to produce. We see lasting value in a rigorously tested method that researchers can use to keep generating high-quality data across domains.">
</picture>

This repository contains the open-source CAPS generation method. The resulting **22,823-example (~23K) five-domain reasoning dataset** (`3,675` parents and `19,148` children from `463` sources) is **now freely available for research on Hugging Face** (`jerogo/CAPS`, linked above).

## Released dataset and five-domain results

### Five-domain dataset (`jerogo/CAPS`)

| Domain | Sources | Parents (CE) | Children (CF) | Total |
| --- | ---: | ---: | ---: | ---: |
| Finance | 90 | 720 | 4,571 | 5,291 |
| Law | 90 | 720 | 4,416 | 5,136 |
| Mathematics | 93 | 744 | 3,863 | 4,607 |
| Medical evidence | 100 | 771 | 3,705 | 4,476 |
| Programming (Code) | 90 | 720 | 2,593 | 3,313 |
| **All five domains** | **463** | **3,675** | **19,148** | **22,823** |

Load directly via `datasets.load_dataset("jerogo/CAPS")`. The release is partitioned into five non-overlapping splits: `train` (17,808), `medical` (4,384, paired with study materials), `test` (248 held-out math families), `exceptions` (290 code children with independent-solver disagreement), and `review` (93 audit items).

### Downstream post-training gains (`Qwen2.5-7B-Instruct`)

| Domain | Post-training method | Base | CAPS (ours) | Gain |
| --- | --- | ---: | ---: | ---: |
| Mathematics | Full-parameter SFT | 113 / 180 (62.8%) | **134 / 180** (74.4%) | **+11.7 pp** |
| Programming (Code) | LoRA RFT + Online DAPO-RLVR | 16 / 100 (16.0%) | **22 / 100** (22.0%) | **+6.0 pp** |
| Finance | Full-parameter SFT | 10 / 100 (10.0%) | **35 / 100** (35.0%) | **+25.0 pp** |
| Medical evidence | Full-parameter SFT | 28 / 100 (28.0%) | **61 / 100** (61.0%) | **+33.0 pp** |
| Law | Full-parameter SFT | 72 / 100 (72.0%) | **84 / 100** (84.0%) | **+12.0 pp** |

## One source, two decisions

A rectangular mat measures 6 m by 4 m. Its perimeter is 20 m. A solver can count every edge and get the right answer.

| Stage | What the solver sees | What the answer reveals |
| --- | --- | --- |
| **Capability Expansion (CE)** | A 9 × 7 m mat and an 8 × 5 m mat lie side by side, with their bottom edges aligned. How much tape covers the outside boundary? | Adding the perimeters gives 58 m. The 5 m seam is counted twice, so the boundary is **48 m**. The solver must distinguish exposed edges from internal ones. |
| **Conditional Fuzzing (CF)** | Raise the smaller mat by 4 m along the same shared line. Keep everything else fixed. | Subtracting the smaller mat’s full height twice still gives 48 m. The shared interval now runs from 4 m to 7 m. Only 3 m is hidden on each side, so the answer is **52 m**. |

CE retains a source inference and adds one necessary decision. CF changes one condition of a verified parent. Before writing a child, the author records the expected change in the answer, an invariant, a new evidence requirement, or a change in whether the problem can be solved uniquely.

Both strategies must succeed on the preceding task. On the new task only the corrected strategy may succeed, and the first meaningful difference must occur at the intended decision. A blind solution, anonymous grading and separate review check each version. Only admitted parents can produce children. The [Skill](skills/caps/SKILL.md) describes the checks, and the [shared implementation](caps/pipeline.py) applies them.

## Run CAPS

Use Python 3.10 or later from the repository root. Both versions use only the standard library. Run the offline tests with `python -B -m unittest`.

| Version | Who coordinates the work | Start here |
| --- | --- | --- |
| **Agent** | A Skill guides agents in separate contexts. A local session validates each handoff. | [caps-problem-setter](skills/caps-problem-setter/SKILL.md) · [agent.py](agent.py) |
| **API** | Python sends role-specific prompts to an author and a reviewer through a Chat Completions compatible service. | [api.py](api.py) · [prompts](caps/prompts.py) |

### Agent version

Start with [caps-problem-setter](skills/caps-problem-setter/SKILL.md), the English edition of the Skill we use to author and verify problems. It includes our [sibling design process](skills/caps-problem-setter/references/sibling-generation.md), [admission records](skills/caps-problem-setter/references/run-record.md), [worked family](skills/caps-problem-setter/references/worked-family.md), [source-first checks](skills/caps-problem-setter/references/ce-preflight.md) and [matched controls](skills/caps-problem-setter/references/capability-pairs.md). Use it directly in an agent host. The optional [English session guide](skills/caps/SKILL.md) explains the local runner for ordinary CE and CF.

The full Skill defaults to eight parents per source and eight children per admitted parent. The local trial starts with one of each. Pass `--parents 8 --children 8` for the full design. Run the original checks with `python -B -m unittest discover -s skills/caps-problem-setter/scripts`.

**Try a complete family offline.** The [walkthrough](skills/caps/references/worked-family.md) follows a parent and a child through 15 handoffs, then shows how three deliberately flawed cases fail verification. The exercise uses scripted replies and the real admission checks.

```sh
python skills/caps/scripts/rehearse.py
```

For your own problems, follow the [handoff contract](skills/caps/references/handoffs.md), [design parents](skills/caps/references/expansion.md), [plan child edits](skills/caps/references/conditional-fuzzing.md) and [diagnose failed checks](skills/caps/references/verification.md). The [domain guide](skills/caps/references/domains.md) covers all five domains. Resume an existing session from the revision that created it.

To use the runner, start a one-parent, one-child session with the built-in geometry problem.

```sh
python agent.py init demo 1 --output runs/agent
```

The command prints the path to a task packet. Give just that packet to a fresh worker. Save its response as `reply.json` with the packet’s `request_id` and an `items` array matching the requested fields. Submit each response until the command returns a summary.

```sh
python agent.py step runs/agent --reply reply.json
```

Omit `--reply` to recover the current packet. Once complete, verify all handoffs with `python agent.py step runs/agent --replay`. The local runner makes no model calls. The agent host provides the workers and their isolation.

### API version

Preview the first design request and the expected number of calls offline.

```sh
python api.py demo 1 writer reviewer --parents 1 --children 1 --dry-run
```

For a live run, supply the versioned service endpoint and access token through the local environment variables `CAPS_ENDPOINT` and `CAPS_TOKEN`. The client appends `/chat/completions`. A separate reviewer can use `CAPS_REVIEW_ENDPOINT` and `CAPS_REVIEW_TOKEN`. A different remote endpoint requires its own token. Replace `writer` and `reviewer` with the corresponding model identifiers.

```sh
python api.py demo 1 writer reviewer --parents 1 --children 1 --max-calls 20 --output runs/api
```

This command sends source material to the configured service and may incur charges. A first-pass run takes 15 calls if all checks pass. The API defaults to eight parents and eight children per admitted parent, or 435 calls per source if every first draft passes. Set `--children 0` for CE alone. Retries, revisions and adjudication count toward the call limit.

Repeat the same command to resume. Add `--replay` to verify the saved responses offline. A request without a recorded response stops the run to avoid accidental resubmission. Keep the run directory private.

## Bring your own sources

Replace `demo` with a UTF-8 JSON or JSONL file and set the next argument to the number of sources. A minimal training record looks like this.

```json
{"source_id":"s1","domain":"math","split":"train","question":"A square has area 36 square metres. Find its perimeter and justify the answer.","official_answer":"24 m"}
```

Only `source_id` and `question` are required. Optional fields include `domain`, `split`, `materials`, `official_answer` and `version`. Add `--holdout held.jsonl` to screen against held-out questions and source IDs. Reserve whole source families before generation. Text matching can miss paraphrases. Use only material that you have permission to process.

| Output | Contents |
| --- | --- |
| `public.jsonl` | Task identifiers and student-facing questions |
| `accepted.jsonl` | Admitted questions, answers, source lineage and verification references |
| `decisions.jsonl` | Individual attempts, checks and outcomes |
| `summary.json` | First drafts, revisions, admissions, unfilled slots and technical failures |

After replay, run `python export.py runs/api runs/train.jsonl` or use `runs/agent` as the input directory. The exporter checks the admission records and writes user–assistant pairs only for roots explicitly marked `train`. The built-in demo uses the development split and therefore exports zero training examples.

## Evaluation scope

The published workflow reproduces generation, filtering and training-data export. It does not bundle checkpoints, training corpora or benchmark runners. Downstream experiments used domain-appropriate evaluation procedures: Finance, Law and Programming (`22/100` on frozen TACO Medium) selected checkpoints on the reported evaluation sets; for Programming, an unbiased checkpoint selected strictly on an unseen 9-source 72-problem CAPS dev set reached `19/100` on TACO Medium and `14/72` (vs. `8/72` base) on the dev set. Medical evidence used a 694-train / 77-val split, and Mathematics (`134/180`; first-pass `132/180`) includes two successful decoding retries. Programming synthesis in this repository uses written traces and proofs; the runner never executes submitted programs. Independent contexts can still share model errors, so review domain-specific evidence before training.
