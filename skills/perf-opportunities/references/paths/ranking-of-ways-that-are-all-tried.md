# Ranking of ways that are all tried

Problem: Rank candidates by a cheap estimate, keep a fixed number of them and give each one a full trial.

Search words: scoring, pruning

## Versions

- **A**: the candidates are always ranked
- **B** `astcenc-019`: a test first: if as many are kept as there are, the ranking is left out

## Go straight to

- hits: all candidates are kept: **B** (`astcenc-019`). Gain over A 1.24-1.29x.
- hits: half of them are kept: **A**. Gain over B 1.00x.
- Anything else: **B** (`astcenc-019`), the best over all measured cases without special needs. Gain over A 1.00-1.29x.

## Notes

- See the path `pattern-with-the-best-fit` if the number of trials is the problem.
- Without the ranking the trials run in the given order; for equal errors another candidate can win, unless the choice does not depend on the order.
