# Worked family · From perimeter to exposure

Run `python skills/caps/scripts/rehearse.py` at the repository root. The exercise submits scripted replies to the real session runner in temporary directories. It checks arithmetic, routing, acceptance and rejection. It provides no independent model judgment and cannot be used as an estimate of generation quality.

## Source

A rectangle is 6 m by 4 m. Its perimeter is twice the sum of both dimensions, or 20 m. Summing every side works. Summing only the exterior sides also works because all sides are exposed.

## Parent · Decide which edges count

Mat A is 9 m wide and 7 m high. Mat B is 8 m wide and 5 m high, placed immediately to A's right with the bottom edges aligned. P and Q lie 2 m above the bottom on A's left and right sides respectively. Only the outer boundary is taped. Decide whether each point is on the tape, compute its length and justify both classifications.

The original perimeters sum to 32 + 26 = 58 m. The shared vertical interval is [0, 5]. Both copies of that internal seam must be removed, so the answer is 58 − 2 × 5 = **48 m**.

| Observation | Count every original edge | Count only exposed edges |
| --- | --- | --- |
| P lies on the tape | True | True |
| Q lies on the tape | True | False |
| Length | 58 m | 48 m |
| First incorrect decision | Counts the seam as exposed | None |

The probes are true then false in conceptual order. The runner can shuffle them. A grader must follow packet order. Both attempts have the same dimensions and arithmetic up to exposure. The resulting signature is `1,1,0,1` with an identifiable decision and a probe error.

## Child · Determine the actual overlap

Freeze the edit before writing. Move B's bottom from height 0 to height 4 m. Protect the sizes, horizontal contact, P, Q and requested outputs. The focus is outside tape length in metres. The primary relation is `change`. Predict 48 m to 52 m.

The shared interval becomes [0, 7] intersected with [4, 9], or [4, 7]. Its length is 3 m. Both P and Q are now exposed. The new total is 58 − 2 × 3 = **52 m**.

Two strategies previously agreed. Subtracting the entire shorter side and subtracting just the overlap both gave 48 m. After the edit the former still subtracts 10 m and produces 48 m. The correction subtracts 6 m. The changed classification of Q is a secondary effect. It does not replace the frozen length comparison.

## Deliberate failures

| Run | What changes | Expected result |
| --- | --- | --- |
| `accepted` | One declared edit with the predicted length | One parent, one child, 15 handoffs |
| `unobserved` | The required contrast cannot be read from the shortcut submission | No parent and no child planning |
| `extra-edit` | The child also changes the height of P, leaving the arithmetic and classifications intact | Parent retained, child rejected on F |
| `prediction` | The plan anticipates 54 m, the two extracted states give 48 and 52 m | Parent retained, child rejected on L |

The exercise disables retries to expose the first decision. In a live run the proper repair for a second edit is to restore the protected fact. A wrong prediction belongs in the failure record. Changing it after seeing the answer would destroy the test.
