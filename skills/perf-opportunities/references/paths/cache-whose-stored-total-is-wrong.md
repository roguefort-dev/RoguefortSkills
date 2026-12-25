# Cache whose stored total is wrong

Problem: A cache on disk keeps its total size as a number in a file; if the number is wrong, entries are deleted for nothing or too few leave.

Search words: eviction, size accounting, recount, drift

## Versions

- **A**: the stored number is trusted
- **B**: the entries are counted again at every start of the program
- **C** `mesa-148`: the number is tested: if it is negative or impossibly large, or if nothing is left to delete, the entries are counted again
- **D** `harfbuzz-050`: each of 256 folders has a number of its own, and each start counts one folder again

## Go straight to

- hits: the number is right; use: cost of a request (fewest units): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- hits: the number is far too large; use: cost of a request (fewest units): **C** (`mesa-148`). Gain over A 1.19x, B 1.00x, D 1.19x.
- hits: the number drifts away at each stop of the program; use: cost of a request (fewest units): **B**. Gain over A 1.04x, C 1.04x, D 1.04x.
- hits: the number is too small; use: the cache must keep its limit (fewest % of the limit): **B**. Gain over A 1.50-1.78x, C 1.50-1.78x, D 1.50-1.76x.

## Notes

- This is a counted model: a miss costs 100, a hit 1 and each entry that is looked at 1. Counting again costs more if each entry is a call to the file system.
- The test of C finds only impossible numbers; a number that is a little wrong stays.
- Test first whether a new entry alone is larger than the limit: else the cache is emptied for it in vain.
- Not exactly the same result: within which entries are still there.
