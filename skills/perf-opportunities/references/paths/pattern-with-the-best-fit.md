# Pattern with the best fit

Problem: Choose, for a block of colours, the one of 256 ways to split it into two groups whose full trial gives the smallest error.

Search words: bc7, texture compression, covariance

## Versions

- **A**: every way gets the full trial
- **B** `meshopt-042`: before each trial a cheap lower bound of its error is worked out; the trial is left out if the bound is not below the best error so far
- **C** `embree-004`: all lower bounds first; then trials from the lowest bound on, until the bound is not below the best error
- **D** `tantivy-008`: as B, and after the first group the trial stops if its error and the bound of the second group are too much
- **E** `x264-006`: as D, but with a guess for the second group that may be too high. Not exact.
- **F** `speexdsp-005`: a trial only for the 4 ways with the lowest bounds. Not if the error may rise by a few per cent at most. Not exact.
- **G** `speexdsp-005`: a trial only for the 16 ways with the lowest bounds. Not if the error may rise by a few per cent at most. Not exact.
- **H** `speexdsp-005`: a trial only for ways whose predicted gain is at least 0.9 of the best predicted gain. Not if the error may rise by a few per cent at most. Not exact.
- **I** `speexdsp-005`: the same with 0.6 of the best predicted gain. Not exact.
- **J** `opus-003`: a very cheap estimate from one sum of the colour channels leaves 48 ways, their lower bounds leave 6, and only these get a trial. Not if the error may rise by a few per cent at most. Not exact.

## Go straight to

- shape: noise, an edge between two ramps, or all kinds of blocks mixed: **H** (`speexdsp-005`). Gain over A 21-36x, B 10-23x, C 9.4-19x, D 9.9-20x, E 11-18x, F 6.3-9.9x, G 7.3-11x, I 3.1-3.9x, J 2.1-3.2x.
  - If the error may rise by a few per cent at most: **I** (`speexdsp-005`). Gain over A 6.1-9.9x, B 2.7-6.3x, C 2.5-5.4x, D 2.7-5.4x, E 3.0-4.9x.
    - If the result must be exact: **C** (`embree-004`). Gain over A 1.27-3.7x, B 1.04-1.19x, D 0.94-1.07x.
- shape: smooth ramps, or an edge between two plain colours: **H** (`speexdsp-005`). Gain over A 11-39x, B 14-46x, C 14-47x, D 12-40x, E 12-38x, F 3.1-9.7x, G 3.6-12x, I 3.1-4.1x, J 1.07-3.4x.
  - If the error may rise by a few per cent at most: **I** (`speexdsp-005`). Gain over A 2.9-11x, B 3.6-13x, C 3.7-13x, D 3.2-11x, E 3.0-10x.
    - If the result must be exact: **A**. Gain over B 1.19-1.24x, C 1.22-1.28x, D 1.03-1.09x.
- Anything else: **D** (`tantivy-008`), the best over all measured cases without special needs. Gain over A 0.91-3.4x.

## Notes

- See the path `ranking-of-ways-that-are-all-tried` if a list of candidates is ranked and then cut to a number.
- See the path `nearest-stored-line` if the candidates are stored lines and the points one small group.
- See the path `best-of-a-list-by-a-costly-score` if the score has a cheap and an expensive part.
- See the path `refine-many-divisions` if few ways are left, and each one is refined in several rounds.
- See the path `settings-tried-for-each-structure` if each structure is tried with several precisions.
- The loss of an approximate version depends on the picture. Largest rise of the error over the kinds of blocks tried: E 7 per cent, I 5, J 15, G 27, H 44 (an edge between two ramps), F 46 (smooth ramps). Measure it on your own pictures.
- The bound must never lie above the error of the trial, also after rounding; take a little off.
- Not exactly the same result: within the loss of fit of the versions that are marked as approximate; the others find the best one.
