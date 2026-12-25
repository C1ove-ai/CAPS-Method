# A worked family from a development run

The geometry source `DEV-RIBBON-1` v1 asks for the perimeter of a rectangle of length 6 and width 4. The verified answer is 20. This example shows how “count each original side once” became a testable decision and how changing one condition tested transfer.

## From source to parent

The parent retains the sum of rectangle perimeters and adds a decision about whether a segment of an original side remains exposed. Before drafting, the author froze two strategies, two point probes and a whole-answer rubric requiring explanations of both points and the total length. Both strategies shared one verified source solution.

> An exhibition hall uses two rectangular mats to cover a region of the floor. Mat A is 9 m wide and 7 m high. Mat B is 8 m wide and 5 m high. B lies immediately to the right of A, with its left edge on the same line as A's right edge. The interiors do not overlap. Take the bottom of A as height zero. The bottom of B is at height 0 m.
>
> Points P and Q lie on the left and right edges of A respectively, each 2 m above the bottom of its edge. Staff place tape only along the outside boundary of the combined region. Which of P and Q lie on the tape? How many metres of tape are needed? Explain both classifications and show the length calculation.

**Verified reference answer.** P lies on the boundary and Q does not. The space to the left of P is empty. A's right edge and B's left edge coincide over the height interval [0, 5]. Q lies inside that interval at height 2 m with mat on both sides. The perimeters are 32 m and 26 m. Their sum counts the seam twice, and neither copy needs tape. The outside length is 32 + 26 − 2 × 5 = **48 m**.

Both strategies started from the perimeters 32 m and 26 m and correctly classified P as exposed. The shortcut counted every original edge as part of the exterior, classified Q as exposed and returned 58 m. The correction inspected both sides of each edge and removed the internal seam.

The probes asked whether P and Q were on the tape, in that order. The gold observations were `(true, false)`. The shortcut gave `(true, true)` and the correction gave `(true, false)`. Anonymous whole-answer grades in source-shortcut, source-corrected, parent-shortcut, parent-corrected order were `1,1,0,1`. An independent blind solution and an enumeration of exposed unit edges both gave 48 m. The parent passed within the scope of this development run.

## From parent to child

After parent admission, the author froze the single primary relation `change`. The comparison focused on the requested tape length in metres, with a prediction of 48 m to 52 m. The only edit changed the height of B's bottom edge from 0 m to 4 m. The dimensions, orientation, point locations and both questions were protected. The following is the English translation of the child sent for blind solving.

> An exhibition hall uses two rectangular mats to cover a region of the floor. Mat A is 9 m wide and 7 m high. Mat B is 8 m wide and 5 m high. B lies immediately to the right of A, with its left edge on the same line as A's right edge. The interiors do not overlap. Take the bottom of A as height zero. The bottom of B is at height 4 m.
>
> Points P and Q lie on the left and right edges of A respectively, each 2 m above the bottom of its edge. Staff place tape only along the outside boundary of the combined region. Which of P and Q lie on the tape? How many metres of tape are needed? Explain both classifications and show the length calculation.

**Verified reference answer.** Both P and Q lie on the outside boundary. The space to the left of P is empty. B starts at height 4 m, so the space to the right of Q at height 2 m is also empty. A's right edge spans [0, 7] and B's left edge spans [4, 9]. Their overlap is [4, 7], a length of 3 m. The perimeters are 32 m and 26 m. Their sum counts both copies of the seam, which requires no tape. The total is 32 + 26 − 2 × 3 = **52 m**.

| Check | Observation |
| --- | --- |
| Q | The blind solution classified both points as taped and showed the complete calculation for 52 m. Counting exposed unit edges independently gave 52 m. |
| F | Comparing the two public problems revealed only the declared substitution of the bottom-edge height. |
| D | Both procedures passed the complete parent. One treated B's entire left edge as the seam. The other intersected the two height intervals. On the child, the first still subtracted two lengths of 5 m and returned 48 m. The second subtracted two lengths of 3 m and returned 52 m. Both classified P and Q correctly. Anonymous grading accepted only the second submission. |
| L | The two blind solvers independently extracted unique lengths of 48 m and 52 m from their respective answers, confirming the frozen prediction. The changed classification of Q was recorded as a secondary effect. |

The first version and first strategy pair in each slot yielded one admitted parent and one admitted child with zero revisions. Local programs executed the strategies. Blind solving and anonymous grading used separate contexts of the same model. Duplicate screening covered only the original development source and candidates in this run. The holdout index contained one development problem. This example establishes that the procedure ran on this family. It does not estimate cross-domain yield, coverage or student training gains.
