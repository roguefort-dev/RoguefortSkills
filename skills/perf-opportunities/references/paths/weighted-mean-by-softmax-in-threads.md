# Weighted mean by softmax in threads

Problem: Several threads work out the mean of many vectors, weighted by the exponential of a score for each, and wait for each other to find the largest score.

Search words: attention, log-sum-exp, barrier, parallel reduction

## Versions

- **A**: each thread finds the largest score of its part; behind a barrier all scores are worked out again and added up
- **B** `speexdsp-052`: the same, but the scores are kept in an array for the second pass. Not if there is no room for one number for each vector.
- **C** `ggmlvk-004`: no barrier: each thread keeps the largest score so far and corrects its sums when a larger one comes; the caller joins the parts by the same rule
- **D** `ggmlvk-004` + `eigen-062`: the same, but a thread works in blocks of 64 scores and corrects its sums at most once for each block

## Go straight to

- size: about 1,000 vectors: **D** (`ggmlvk-004` + `eigen-062`). Gain over A 1.38-1.48x, B 1.06-1.15x, C 1.36-1.99x.
- size: more vectors than the caches hold: **C** (`ggmlvk-004`). Gain over A 1.37-1.38x, B 1.03-1.04x, D 1.00x.
- Anything else: **D** (`ggmlvk-004` + `eigen-062`), the best over all measured cases without special needs. Gain over A 1.37-1.48x.

## Notes

- See the path `weighted-mean-by-softmax` if there is only one thread.
- Sums of a part count only together with the largest score of that part. Bring both to the larger of the two scores before they are added.
- A part in which every vector is masked has no largest score: leave it out when the parts are joined.
- The threads were waiting in a loop already and each had a core of its own. On a busy machine a barrier costs more.
- Not exactly the same result: within rounding.
