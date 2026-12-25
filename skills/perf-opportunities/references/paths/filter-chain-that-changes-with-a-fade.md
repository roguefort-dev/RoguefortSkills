# Filter chain that changes with a fade

Problem: Short filters run one behind the other; some get new weights, and for a few blocks the outputs of the old and the new chain are faded into each other.

Search words: crossfade, fir, click, cascade

## Versions

- **A**: both chains run from the first filter to the last
- **B** `tan-028`: the filters before the first one that changes run once; from there on the old and the new chain run side by side

## Go straight to

- shape: the first filters keep their weights: **B** (`tan-028`). Gain over A 1.10-1.60x.
- shape: the very first filter changes as well: **A**. Gain over B 1.00x.
- Anything else: **B** (`tan-028`), the best over all measured cases without special needs. Gain over A 1.00-1.60x.

## Notes

- The new chain starts with a copy of the past inputs of the old one, only for the filters that run twice.
- The more filters stand before the first change, the more is saved. If the order of the filters is free, put those that change often last.
