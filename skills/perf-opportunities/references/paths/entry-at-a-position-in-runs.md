# Entry at a position in runs

Problem: A list of runs (first value and count) stands for one long list; find the entry at a position.

Search words: run-length, rle, rank

## Versions

- **A**: each question walks the runs and adds up their counts
- **B** `pcsx2-147`: all entries are written into one array first, then each question is one read. Takes more memory.
- **C**: the sums of the counts are stored first, then each question is a binary search

## Go straight to

- use: asked once: **A**. Gain over B 19-29x, C 2.1-2.9x.
- use: asked about 50 times: **C**. Gain over A 2.0-29x, B 1.95-6.8x.
- use: asked thousands of times: **B** (`pcsx2-147`). Gain over A 11-387x, C 4.0-9.0x.
  - If memory is tight: **C**. Gain over A 2.4-96x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.35-96x. Slower than A in "8 runs of 100, asked 1 times, ns per question" (compiled for plain x86-64).

## Notes

- See the path `first-record-that-covers-each-item` if the ranges can overlap and the first one counts.
- The time to make the array or the sums is part of the measured time. Make them again when a run changes.
- The sums of C need a number type that holds the length of the whole list.
