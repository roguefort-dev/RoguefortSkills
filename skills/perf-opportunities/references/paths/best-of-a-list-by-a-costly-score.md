# Best of a list by a costly score

Problem: Choose the best of 32 candidates by a score that has a cheap and an expensive part.

Search words: satd, rate-distortion, lower bound

## Versions

- **A**: the whole score of all candidates
- **B** `speexdsp-005`: the cheap part of all; the expensive part only for the four that are best by it. Not exact.

## Go straight to

- hits: the cheap part says much about the whole score: **B** (`speexdsp-005`). Gain over A 2.8-6.6x.
  - If the result must be exact: **A**.

## Notes

- See the path `nearest-stored-line` if a proven bound can leave candidates out without a loss.
- See the path `pattern-with-the-best-fit` if the candidates are ways to split one block into two groups.
- See the path `sum-that-is-compared-with-a-limit` if one sum is compared with a fixed limit.
- Where the cheap part said much, B chose another one in about 2 of 100 lists. Count this on your own data first.
- Not exactly the same result: within the choice: B can miss the best one.
