# Take nearly the largest

Problem: From a small list of 4 to 64 entries take one with a large weight, let its weight grow, and put it back.

Search words: move to front, bubble, priority, frequency, sorted

## Versions

- **A**: the whole list is searched for the largest weight
- **B**: a binary heap; the entry is taken out and put in again
- **C** `lucene-043`: 64 slots; an entry stands at the slot given by the leading zeros of its weight, or the next free one. Not exact.
- **D** `envoy-021`: a list for each power of two, and a word with a bit for each list in use. Not exact.
- **E** `rocksdb-006`: a binary heap; the weight of the top is changed in place, then the entry sinks. Not if other entries are taken before the first one is back.

## Go straight to

- use: one entry is out at a time: **E** (`rocksdb-006`). Gain over A 2.2-16x, B 2.5-5.9x, C 1.58-1.81x, D 2.3-2.6x.
  - If other entries are taken before the first one is back: **C** (`lucene-043`). Gain over A 1.20-9.9x, B 1.38-3.8x, D 1.37-1.48x.
    - If the result must be exact: **B**. Gain over A 0.87-2.7x. Slower than A in "4 entries, 1 out at a time" (compiled for plain x86-64).
- use: 8 entries are out at the same time: **C** (`lucene-043`). Gain over A 1.23-11x, B 1.39-4.2x, D 1.40-1.52x.
  - If the result must be exact: **B**. Gain over A 0.89-2.6x. Slower than A in "4 entries, 8 out at a time" (compiled for plain x86-64).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.87-2.7x. Slower than A in "4 entries, 1 out at a time" (compiled for plain x86-64).

## Notes

- See the path `take-one-of-the-largest` if the weights change in place and there are hundreds of entries or more.
- The weights must not change while an entry stands in the list.
- Not exactly the same result: within how large the weight is: D takes an entry of the same power of two as the heaviest; C mostly does too, but a heavy entry that found its slot taken stands behind lighter ones.
