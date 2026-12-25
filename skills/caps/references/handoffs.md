# Handoffs and records

## Starting a session

Run commands at the repository root. Use a new output directory per design. A single source may be a JSON object. A batch can be a JSON array or one object per line.

```json
{"source_id":"s1","domain":"math","split":"train","version":"1","question":"A rectangle is 6 m by 4 m. What is its perimeter? Explain.","official_answer":"20 m"}
```

```sh
python agent.py init sources.jsonl 1 --parents 2 --children 1 --revisions 1 --language English --output runs/trial
```

The count selects sources in file order. Parents range from 1 to 8, children from 0 to 8 per admitted parent, revisions from 0 to 2. For Chinese output use `--language Chinese`. For just parents use `--children 0`. Add `--holdout held.jsonl` with public questions and optional source IDs.

An exact source ID match or a sufficiently similar source question reserves its family. Candidates are screened against the selected source questions, other slots and the supplied holdout. The text filter uses normalized equality and character five-gram Jaccard similarity of at least 0.8 against holdout text. Review semantic duplicates and shared sources across runs separately. A held-out root can still be processed for evaluation. Only a root marked `train` is eligible for export.

## Routing

The coordinator reads the file named by `request`. Supply its contents to a fresh worker with no access to old messages, other packets, filenames or the session directory. Honor the packet's required output types. An isolated worker can return just the items. The coordinator may attach the original request ID verbatim when saving the response.

| Role | Input boundary and decision |
| --- | --- |
| `source` | Public source and materials only. Derive the result and note ambiguity. |
| `certify` | Source, submission and available benchmark answer. Recompute all obligations. |
| `ce_plan`, `repair` | Work from this source. Freeze distinct decisions or revise the failed design from its evidence. |
| `ce_write`, `cf_write` | Draft one self-contained question, two submissions and a reproducible check. |
| `blind` | Question only. Never reveal ancestry, plans, probes, candidate answers or the expected label. |
| `grade` | Question and shuffled submissions. Grade each complete answer independently. |
| `probe` | Question, anonymous submissions and shuffled statements. Compute truth and observations separately. |
| `cf_plan` | Direct admitted parent and requested slots. Bind the exact fingerprint before drafting. |
| `state` | One question, its answer and neutral focus. Never disclose the opposite side or prediction. |
| `ce_review`, `cf_review` | Compare evidence, isolate the divergence and request adjudication when grades conflict. |
| `arbitrate` | Recompute both judgments from the question, anonymous attempts and blind solution. |

For one parent and one child, a first-pass session consists of three source and planning packets, five parent checks including writing, one child plan and six child steps including two separate state extractions. Revisions and arbitration add handoffs.

## Reply contract

A source reply for the geometry example has this shape. Replace the sample request ID with the exact value in the open packet.

```json
{
  "request_id": "copy-the-current-request-id",
  "items": [
    {"id":"task","solution":"Two sides of each length give 2(6+4) metres.","result":"20 m","ambiguity":"none"}
  ]
}
```

Every item must have exactly the names in `fields`. For a planning packet use each string key in `inputs.slots` once, including `"1"` for a single slot. For other packets use `"task"`. Keep all strings nonempty. Use JSON booleans and only use null where explicitly permitted. Preserve the order of indexed submissions and statements.

```sh
python agent.py step runs/trial --reply reply.json
python agent.py step runs/trial
```

The first command validates and records one reply. The second prints the current request without submitting anything. A schema error leaves the same request open. Recover the current ID before resubmitting after an interruption. Keep accepted replies immutable. If the implementation changed, resume from the original checkout. Never edit the manifest to force a match.

## Evidence without a runner

Keep a separate entry per source, slot and version. Save the original question and split, source solution and certification, design before drafting, author check, blind response, anonymous order, both submissions, original grades, probe observations or side extractions, review, any arbitration, screen results, final decision and repair reason. A child also needs the exact accepted parent reference, frozen intervention and both observed states.

Use `pending` for missing evidence and record the missing step. A closed rejection needs a reason. When only a draft is requested, mark the unchecked fields as untested. A handwritten record cannot be resumed by passing it to `agent.py step`. That command needs a session created by `init`.

## Delivering a run

Verify completed records with `python agent.py step runs/trial --replay`. Read `summary.json` for CE and CF counts, `decisions.jsonl` for attempt-level outcomes and `accepted.jsonl` for admitted answers. Only `public.jsonl` belongs in the solver context.

Report first accepted over requested and final accepted over requested, with draft and revision counts alongside them. Child targets depend on admitted parents. When no parent qualified, report no child attempts and leave the conditional rate undefined. Record the holdout scope, worker independence and any unverified checks.
