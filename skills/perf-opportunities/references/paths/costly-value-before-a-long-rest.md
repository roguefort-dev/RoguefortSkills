# Costly value before a long rest

Problem: The answer for a key needs a costly first value and then a long rest, which is often left out; keep answers in a table, since keys come again.

Search words: lookup

## Versions

- **A**: an entry is written when the whole answer is ready
- **B** `stockfish-041`: the first value is written as soon as it is known, with a mark that the rest is missing; the answer is added later

## Go straight to

- hits: 30% of the questions or more stop after the first value, and keys come again: **B** (`stockfish-041`). Gain over A 1.16-3.3x.

## Notes

- See the path `part-that-depends-on-little` if several answers share the same slow part.
- Every reader must look at the mark. An early entry must not overwrite a complete one that is worth more.
- In the measurement the rest costs five times as much as the first value, and each key comes about four times. The cheaper the first value is and the fewer keys come again, the less is gained.
