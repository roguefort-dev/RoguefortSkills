# Mode for each block

Problem: Find the cheapest of 13 ways to predict a block, where the exact cost of each way takes long.

Search words: satd, mode decision, intra prediction, pruning

## Versions

- **A**: the exact cost of all 13 ways
- **B** `speexdsp-005`: a quick estimate for all, the exact cost for the best four that are close to the leader. Not exact.
- **C**: a better estimate for all, the exact cost for the best three. Not exact.
- **D** `speexdsp-005`: the quick estimate for all, the better one for six, the exact cost for two. Not exact.
- **E**: the winner of the quick estimate is taken. Not if the cost must stay within about ten percent on every kind of picture. Not exact.
- **F** `x264-007`: flat and vertical first, horizontal only if vertical was not better; the rest only on the side that was better. Not if the cost must stay within about ten percent on every kind of picture. Not exact.
- **G** `x264-007`: five ways that stand for a family each, then only the family of the winner. Not if the cost must stay within about ten percent on every kind of picture. Not exact.
- **H** `svtav1-033`: only the ways of the kind that won for this block in the first search. Not exact.
- **I**: the way that won in the first search is taken without a new choice. Not exact.

## Go straight to

- use: a block is searched for the first time: **E**. Gain over A 3.0-5.7x, B 1.22-2.1x, C 1.61-2.1x, D 1.22-1.55x, F 0.79-2.1x, G 1.60-3.1x. Slower than F in "noisy, step 16: ns per block" (compiled with AVX-512).
  - If the cost must stay within about ten percent on every kind of picture: **D** (`speexdsp-005`). Gain over A 2.2-4.3x, B 1.00-1.33x, C 1.28-1.37x.
    - If the result must be exact: **A**.
- use: the same block is searched again with a slightly other setting: **I**. Gain over A 12-14x, B 3.1-6.5x, C 4.0-7.6x, D 3.0-5.9x, E 2.2-4.4x, F 2.9-5.8x, G 6.4-7.7x, H 2.9-3.2x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `candidates-with-lower-bounds` if a cheap bound can rule candidates out without a mistake.
- See the path `edges-for-many-modes` if the modes are settled, and preparing their edge samples takes long.
- Measure the loss on your own pictures: on smooth and detailed ones a quick estimate loses most, on noisy ones hardly anything.
- Not exactly the same result: within the total cost: the versions that do not suit a limit of ten percent may cost up to about a quarter more on some pictures, the other short ways up to about a tenth.
